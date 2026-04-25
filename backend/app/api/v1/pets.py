from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Request, Cookie
from sqlalchemy.orm import Session
import uuid

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    get_current_active_admin,
    get_optional_current_user,
    limiter,
    cache_manager,
    CACHE_KEY_FEATURED_PETS,
    CACHE_KEY_PETS_LIST,
    DEFAULT_CACHE_TTL
)
from app.services import pet_service
from app.schemas import PetCreate, PetUpdate, PetPublic, PetResponse
from app.schemas.pet import CommentCreate, CommentResponse

router = APIRouter(prefix="/pets", tags=["宠物"])


def get_or_create_session_id(session_id: Optional[str] = Cookie(None)) -> str:
    if not session_id:
        return str(uuid.uuid4())
    return session_id


@router.get("")
@router.get("/")
@limiter.limit("20/minute")
def get_pets(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    is_featured: Optional[int] = Query(None, ge=0, le=1),
    search: Optional[str] = Query(None, min_length=1),
    sort_by: Optional[str] = Query("heat", description="排序方式: heat(热度), views(观看数), likes(点赞数), time(时间)"),
    owner_id: Optional[int] = Query(None, ge=1, description="按用户ID筛选宠物"),
    db: Session = Depends(get_db)
):
    sort_map = {
        "heat": "heat",
        "views": "views",
        "likes": "likes",
        "time": "time"
    }
    sort_param = sort_map.get(sort_by, "heat")
    
    if owner_id is not None:
        pets, total = pet_service.get_pets_with_count(
            db,
            skip=skip,
            limit=limit,
            is_featured=is_featured,
            search=search,
            sort_by=sort_param,
            owner_id=owner_id
        )
        return pagination_response(
            data=[PetPublic.model_validate(pet) for pet in pets],
            total=total,
            page=skip // limit + 1,
            page_size=limit
        )
    
    cache_key = cache_manager.build_list_key(
        CACHE_KEY_PETS_LIST,
        skip=skip,
        limit=limit,
        is_featured=is_featured,
        search=search,
        sort_by=sort_param
    )
    
    cached_data = cache_manager.get(cache_key)
    if cached_data is not None:
        return cached_data
    
    pets, total = pet_service.get_pets_with_count(
        db,
        skip=skip,
        limit=limit,
        is_featured=is_featured,
        search=search,
        sort_by=sort_param
    )
    
    result = pagination_response(
        data=[PetPublic.model_validate(pet) for pet in pets],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )
    
    cache_manager.set(cache_key, result, DEFAULT_CACHE_TTL)
    return result


@router.get("/featured")
@limiter.limit("20/minute")
def get_featured_pets(
    request: Request,
    limit: int = Query(8, ge=1, le=20),
    sort_by: Optional[str] = Query("heat", description="排序方式: heat(热度), views(观看数), likes(点赞数), time(时间)"),
    db: Session = Depends(get_db)
):
    sort_map = {
        "heat": "heat",
        "views": "views",
        "likes": "likes",
        "time": "time"
    }
    sort_param = sort_map.get(sort_by, "heat")
    
    cache_key = f"{CACHE_KEY_FEATURED_PETS}:limit={limit}:sort={sort_param}"
    
    cached_data = cache_manager.get(cache_key)
    if cached_data is not None:
        return cached_data
    
    pets = pet_service.get_featured_pets(db, limit=limit, sort_by=sort_param)
    
    result = success_response(
        data=[PetPublic.model_validate(pet) for pet in pets],
        message="获取精选宠物成功"
    )
    
    cache_manager.set(cache_key, result, DEFAULT_CACHE_TTL)
    return result


@router.get("/{pet_id}")
@limiter.limit("20/minute")
def get_pet(
    request: Request,
    pet_id: int,
    current_user: Optional[User] = Depends(get_optional_current_user),
    session_id: str = Depends(get_or_create_session_id),
    db: Session = Depends(get_db)
):
    pet = pet_service.get_by_id(db, pet_id)
    
    user_id = current_user.id if current_user else None
    pet_service.increment_views(db, pet_id, user_id=user_id, session_id=session_id)
    
    pet_data = PetResponse.model_validate(pet)
    pet_data.is_liked = pet_service.check_is_liked(
        db, 
        pet_id, 
        current_user.id if current_user else None
    )
    
    return success_response(
        data=pet_data,
        message="获取宠物详情成功"
    )


@router.post("", status_code=201)
@router.post("/", status_code=201)
@limiter.limit("20/minute")
def create_pet(
    request: Request,
    pet_data: PetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet = pet_service.create_pet(db, pet_data, current_user.id)
    
    cache_manager.delete_pets_cache()
    
    return success_response(
        data=PetResponse.model_validate(pet),
        message="创建宠物成功",
        status_code=201
    )


@router.put("/{pet_id}")
@limiter.limit("20/minute")
def update_pet(
    request: Request,
    pet_id: int,
    pet_data: PetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet = pet_service.update_pet(db, pet_id, pet_data, current_user)
    
    cache_manager.delete_pets_cache()
    
    return success_response(
        data=PetResponse.model_validate(pet),
        message="更新宠物成功"
    )


@router.delete("/{pet_id}", status_code=204)
@limiter.limit("20/minute")
def delete_pet(
    request: Request,
    pet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pet_service.delete_pet(db, pet_id, current_user)
    
    cache_manager.delete_pets_cache()
    
    return success_response(
        message="删除宠物成功",
        status_code=204
    )


@router.post("/{pet_id}/like")
@limiter.limit("20/minute")
def like_pet(
    request: Request,
    pet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = pet_service.like(db, pet_id, current_user.id)
    
    cache_manager.delete_pets_cache()
    
    return success_response(
        data=result,
        message="点赞成功"
    )


@router.delete("/{pet_id}/like")
@limiter.limit("20/minute")
def unlike_pet(
    request: Request,
    pet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = pet_service.unlike(db, pet_id, current_user.id)
    
    cache_manager.delete_pets_cache()
    
    return success_response(
        data=result,
        message="取消点赞成功"
    )


@router.get("/{pet_id}/comments")
@limiter.limit("20/minute")
def get_comments(
    request: Request,
    pet_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    comments, total = pet_service.get_comments_with_count(
        db,
        pet_id=pet_id,
        skip=skip,
        limit=limit
    )
    return pagination_response(
        data=[CommentResponse.model_validate(c) for c in comments],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.post("/{pet_id}/comments", status_code=201)
@limiter.limit("20/minute")
def create_comment(
    request: Request,
    pet_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    comment = pet_service.create_comment(db, pet_id, comment_data, current_user.id)
    
    cache_manager.delete_pets_cache()
    
    return success_response(
        data=CommentResponse.model_validate(comment),
        message="评论成功",
        status_code=201
    )


@router.delete("/comments/{comment_id}", status_code=204)
@limiter.limit("20/minute")
def delete_comment(
    request: Request,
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
    
    cache_manager.delete_pets_cache()
    
    return success_response(
        message="删除评论成功",
        status_code=204
    )


@router.post("/comments/{comment_id}/like")
@limiter.limit("30/minute")
def like_pet_comment(
    request: Request,
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = pet_service.toggle_comment_like(db, comment_id, current_user.id)
    
    return success_response(
        data=result,
        message="操作成功"
    )


@router.post("/comments/{comment_id}/dislike")
@limiter.limit("30/minute")
def dislike_pet_comment(
    request: Request,
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = pet_service.toggle_comment_dislike(db, comment_id, current_user.id)
    
    return success_response(
        data=result,
        message="操作成功"
    )


@router.get("/comments/all")
@limiter.limit("30/minute")
def get_all_pet_comments(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    pet_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    comments, total = pet_service.get_all_comments(
        db,
        skip=skip,
        limit=limit,
        pet_id=pet_id
    )
    
    comment_list = []
    for comment in comments:
        comment_data = {
            "id": comment.id,
            "pet_id": comment.pet_id,
            "user_id": comment.user_id,
            "parent_id": comment.parent_id,
            "reply_to_user_id": comment.reply_to_user_id,
            "content": comment.content,
            "likes_count": comment.likes_count,
            "dislikes_count": comment.dislikes_count,
            "created_at": comment.created_at,
            "user": {
                "id": comment.user.id,
                "username": comment.user.username,
                "nickname": comment.user.nickname,
                "avatar_url": comment.user.avatar_url
            } if comment.user else None,
            "reply_to_user": {
                "id": comment.reply_to_user.id,
                "username": comment.reply_to_user.username,
                "nickname": comment.reply_to_user.nickname,
                "avatar_url": comment.reply_to_user.avatar_url
            } if comment.reply_to_user else None,
            "pet": {
                "id": comment.pet.id,
                "name": comment.pet.name,
                "image_url": comment.pet.image_url
            } if comment.pet else None
        }
        comment_list.append(comment_data)
    
    return pagination_response(
        data=comment_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.post("/{pet_id}/feature")
@limiter.limit("20/minute")
def toggle_featured(
    request: Request,
    pet_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    result = pet_service.toggle_featured(db, pet_id)
    
    cache_manager.delete_pets_cache()
    
    return success_response(
        data=result,
        message="成功更新精选状态"
    )
