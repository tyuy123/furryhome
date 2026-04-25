from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models import User, Pet, PetLike, PetComment
from app.schemas import (
    PetCreate, PetUpdate, PetResponse, PetPublic,
    CommentCreate, CommentResponse
)
from app.routers.auth import get_current_user, get_current_active_admin
from app.repositories import pet_repository
from app.services import pet_service

router = APIRouter(prefix="/pets", tags=["宠物"], redirect_slashes=False)


@router.get("", response_model=List[PetPublic])
@router.get("/", response_model=List[PetPublic])
def get_pets(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    is_featured: Optional[int] = Query(None, ge=0, le=1),
    db: Session = Depends(get_db)
):
    query = db.query(Pet)
    
    if is_featured is not None:
        query = query.filter(Pet.is_featured == is_featured)
    
    pets = query.order_by(desc(Pet.created_at)).offset(skip).limit(limit).all()
    return pets


@router.get("/featured", response_model=List[PetPublic])
def get_featured_pets(
    limit: int = Query(8, ge=1, le=20),
    db: Session = Depends(get_db)
):
    pets = db.query(Pet).filter(
        Pet.is_featured == 1
    ).order_by(desc(Pet.created_at)).limit(limit).all()
    return pets


@router.get("/{pet_id}", response_model=PetResponse)
def get_pet(pet_id: int, db: Session = Depends(get_db)):
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物不存在"
        )
    return pet


@router.post("", response_model=PetResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=PetResponse, status_code=status.HTTP_201_CREATED)
def create_pet(
    pet_data: PetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_pet = Pet(
        name=pet_data.name,
        image_url=pet_data.image_url,
        description=pet_data.description,
        is_featured=0,
        owner_id=current_user.id,
        likes_count=0,
        comments_count=0
    )
    
    db.add(new_pet)
    db.commit()
    db.refresh(new_pet)
    
    return new_pet


@router.put("/{pet_id}", response_model=PetResponse)
def update_pet(
    pet_id: int,
    pet_data: PetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物不存在"
        )
    
    if pet.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    update_data = pet_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(pet, key, value)
    
    db.commit()
    db.refresh(pet)
    
    return pet


@router.delete("/{pet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pet(
    pet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物不存在"
        )
    
    if pet.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    db.delete(pet)
    db.commit()


@router.post("/{pet_id}/like")
def toggle_like(
    pet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物不存在"
        )
    
    existing_like = db.query(PetLike).filter(
        PetLike.pet_id == pet_id,
        PetLike.user_id == current_user.id
    ).first()
    
    if existing_like:
        db.delete(existing_like)
        pet.likes_count = max(0, pet.likes_count - 1)
        liked = False
    else:
        new_like = PetLike(pet_id=pet_id, user_id=current_user.id)
        db.add(new_like)
        pet.likes_count += 1
        liked = True
    
    db.commit()
    
    return {
        "liked": liked,
        "likes_count": pet.likes_count
    }


@router.get("/{pet_id}/comments", response_model=List[CommentResponse])
def get_comments(
    pet_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物不存在"
        )
    
    comments, _ = pet_repository.get_comments(
        db,
        pet_id=pet_id,
        skip=skip,
        limit=limit
    )
    
    return comments


@router.post("/{pet_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    pet_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = pet_service.create_comment(
        db,
        pet_id=pet_id,
        comment_data=comment_data,
        user_id=current_user.id
    )
    
    return result


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet_service.delete_comment(
        db,
        comment_id=comment_id,
        user_id=current_user.id,
        is_admin=current_user.is_admin
    )


@router.post("/comments/{comment_id}/like")
def like_pet_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = pet_service.toggle_comment_like(db, comment_id, current_user.id)
    
    return {
        "success": True,
        "data": result,
        "message": "操作成功"
    }


@router.post("/comments/{comment_id}/dislike")
def dislike_pet_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = pet_service.toggle_comment_dislike(db, comment_id, current_user.id)
    
    return {
        "success": True,
        "data": result,
        "message": "操作成功"
    }


@router.post("/{pet_id}/feature")
def toggle_featured(
    pet_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物不存在"
        )
    
    pet.is_featured = 1 if pet.is_featured == 0 else 0
    db.commit()
    
    return {
        "is_featured": pet.is_featured,
        "message": "成功更新精选状态"
    }
