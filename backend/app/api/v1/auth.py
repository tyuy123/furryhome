from typing import Optional, List
from datetime import date
from fastapi import APIRouter, Depends, Query, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    get_current_active_admin,
    limiter
)
from app.services import auth_service, user_service, pet_service, video_service
from app.schemas import UserCreate, UserResponse, UserUpdate
from app.schemas.pet import PetPublic
from app.schemas.video import VideoResponse
from app.schemas.user import Token

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", status_code=201)
@limiter.limit("20/minute")
def register(
    request: Request,
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    user = auth_service.register(db, user_data)
    return success_response(
        data=UserResponse.model_validate(user),
        message="注册成功",
        status_code=201
    )


@router.post("/login")
@limiter.limit("20/minute")
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    access_token = auth_service.authenticate(db, form_data.username, form_data.password)
    return success_response(
        data=Token(access_token=access_token, token_type="bearer"),
        message="登录成功"
    )


@router.get("/me")
@limiter.limit("20/minute")
def get_current_user_info(
    request: Request,
    current_user: User = Depends(get_current_user)
):
    return success_response(
        data=UserResponse.model_validate(current_user),
        message="获取用户信息成功"
    )


@router.post("/change-password")
@limiter.limit("20/minute")
def change_password(
    request: Request,
    old_password: str,
    new_password: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_service.change_password(db, current_user, old_password, new_password)
    return success_response(
        message="密码修改成功"
    )


@router.put("/me")
@limiter.limit("20/minute")
def update_profile(
    request: Request,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = user_service.update_user(db, current_user.id, user_data)
    return success_response(
        data=UserResponse.model_validate(user),
        message="更新资料成功"
    )


@router.get("/me/pets")
@limiter.limit("30/minute")
def get_my_pets(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    pets, total = pet_service.get_user_pets_with_count(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    return pagination_response(
        data=[PetPublic.model_validate(p) for p in pets],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/me/videos")
@limiter.limit("30/minute")
def get_my_videos(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    videos, total = video_service.get_user_videos(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    return pagination_response(
        data=[VideoResponse.model_validate(v) for v in videos],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


router_users = APIRouter(prefix="/users", tags=["用户管理"])


@router_users.get("")
@router_users.get("/")
@limiter.limit("20/minute")
def get_users(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    users = user_service.get_users(
        db,
        skip=skip,
        limit=limit,
        keyword=keyword,
        is_active=is_active
    )
    total = user_service.count_users(db, keyword=keyword, is_active=is_active)
    return pagination_response(
        data=[UserResponse.model_validate(u) for u in users],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router_users.get("/{user_id}")
@limiter.limit("20/minute")
def get_user(
    request: Request,
    user_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    user = user_service.get_by_id(db, user_id)
    return success_response(
        data=UserResponse.model_validate(user),
        message="获取用户信息成功"
    )


@router_users.put("/{user_id}")
@limiter.limit("20/minute")
def update_user(
    request: Request,
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    user = user_service.update_user(db, user_id, user_data)
    return success_response(
        data=UserResponse.model_validate(user),
        message="更新用户成功"
    )


@router_users.delete("/{user_id}", status_code=204)
@limiter.limit("20/minute")
def delete_user(
    request: Request,
    user_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    user_service.delete_user(db, user_id)
    return success_response(
        message="删除用户成功",
        status_code=204
    )


@router_users.post("/{user_id}/toggle-active")
@limiter.limit("20/minute")
def toggle_user_active(
    request: Request,
    user_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    is_active = user_service.toggle_active(db, user_id, current_user)
    return success_response(
        data={"is_active": is_active},
        message="成功更新用户状态"
    )
