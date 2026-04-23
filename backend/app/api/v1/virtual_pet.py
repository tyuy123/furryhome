from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.core import get_current_user
from app.models import User
from app.schemas.virtual_pet import (
    VirtualPetAdopt,
    VirtualPetFeed,
    VirtualPetRename,
    VirtualPetResponse,
    VirtualPetDetailResponse,
    AdoptResult,
    FeedResult
)
from app.services.virtual_pet_service import virtual_pet_service
from app.core.response import success_response, error_response


router = APIRouter(prefix="/virtual-pet", tags=["虚拟宠物"])


@router.get("/me")
def get_my_pet(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet = virtual_pet_service.get_pet_with_current_hunger(db, current_user.id)
    
    if not pet:
        return success_response(
            data=None,
            message="您还没有领养宠物"
        )
    
    pet_data = VirtualPetResponse(
        id=pet.id,
        user_id=pet.user_id,
        name=pet.name,
        hunger=pet.hunger,
        hunger_status=pet.get_hunger_status(),
        is_dead=pet.is_dead,
        pet_type=pet.pet_type,
        created_at=pet.created_at,
        last_feed_time=pet.last_feed_time
    )
    
    detail_data = VirtualPetDetailResponse(
        **pet_data.model_dump(),
        minutes_to_starve=virtual_pet_service.get_minutes_to_starve(pet),
        can_feed=not pet.is_dead
    )
    
    return success_response(
        data=detail_data.model_dump(),
        message="获取宠物信息成功"
    )


@router.post("/adopt")
def adopt_pet(
    data: VirtualPetAdopt,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from app.repositories.virtual_pet_repository import virtual_pet_repository
    
    existing_pet = virtual_pet_repository.get_by_user_id(db, current_user.id)
    if existing_pet:
        if existing_pet.is_dead:
            db.delete(existing_pet)
            db.commit()
        else:
            pet_data = VirtualPetResponse(
                id=existing_pet.id,
                user_id=existing_pet.user_id,
                name=existing_pet.name,
                hunger=existing_pet.hunger,
                hunger_status=existing_pet.get_hunger_status(),
                is_dead=existing_pet.is_dead,
                pet_type=existing_pet.pet_type,
                created_at=existing_pet.created_at,
                last_feed_time=existing_pet.last_feed_time
            )
            
            return success_response(
                data={
                    "success": True,
                    "pet": pet_data.model_dump(),
                    "message": "您已经领养了一只宠物"
                },
                message="您已经领养了一只宠物"
            )
    
    success, message, pet = virtual_pet_service.adopt(db, current_user.id, data.name)
    
    if not success:
        return error_response(
            message=message,
            status_code=400
        )
    
    pet_data = VirtualPetResponse(
        id=pet.id,
        user_id=pet.user_id,
        name=pet.name,
        hunger=pet.hunger,
        hunger_status=pet.get_hunger_status(),
        is_dead=pet.is_dead,
        pet_type=pet.pet_type,
        created_at=pet.created_at,
        last_feed_time=pet.last_feed_time
    )
    
    result = AdoptResult(
        success=True,
        pet=pet_data,
        message=message
    )
    
    return success_response(
        data=result.model_dump(),
        message=message
    )


@router.post("/feed")
def feed_pet(
    data: VirtualPetFeed,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    success, message, hunger_before, hunger_after = virtual_pet_service.feed(
        db, current_user.id, data.food_amount
    )
    
    if not success:
        return error_response(
            message=message,
            status_code=400
        )
    
    pet = virtual_pet_service.get_pet_with_current_hunger(db, current_user.id)
    
    result = FeedResult(
        success=True,
        hunger_before=hunger_before,
        hunger_after=hunger_after,
        hunger_status=pet.get_hunger_status() if pet else "dead",
        message=message
    )
    
    return success_response(
        data=result.model_dump(),
        message=message
    )


@router.post("/rename")
def rename_pet(
    data: VirtualPetRename,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    success, message = virtual_pet_service.rename(db, current_user.id, data.name)
    
    if not success:
        return error_response(
            message=message,
            status_code=400
        )
    
    return success_response(
        message=message
    )


@router.post("/revive")
def revive_pet(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet = virtual_pet_service.get_pet_with_current_hunger(db, current_user.id)
    
    if not pet:
        return error_response(
            message="您还没有领养宠物",
            status_code=400
        )
    
    if not pet.is_dead:
        return error_response(
            message="您的宠物还活着",
            status_code=400
        )
    
    db.delete(pet)
    db.commit()
    
    return success_response(
        message="宠物已移除，请重新领养"
    )
