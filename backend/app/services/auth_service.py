from typing import Optional
from sqlalchemy.orm import Session

from app.models import User
from app.schemas import UserCreate
from app.repositories import user_repository
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.exceptions import (
    BadRequestException,
    ForbiddenException,
    ConflictException
)


class AuthService:
    def register(self, db: Session, user_data: UserCreate) -> User:
        if user_repository.get_by_username(db, user_data.username):
            raise ConflictException("用户名已存在")
        
        if user_repository.get_by_email(db, user_data.email):
            raise ConflictException("邮箱已存在")
        
        hashed_password = get_password_hash(user_data.password)
        
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=hashed_password,
            nickname=user_data.nickname or user_data.username,
            avatar_url=user_data.avatar_url,
            bio=user_data.bio
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return new_user

    def authenticate(self, db: Session, username: str, password: str) -> str:
        user = user_repository.get_by_username(db, username)
        
        if not user or not verify_password(password, user.password_hash):
            raise BadRequestException("用户名或密码错误")
        
        if not user.is_active:
            raise ForbiddenException("用户已被禁用")
        
        access_token = create_access_token(subject=user.id)
        return access_token


auth_service = AuthService()
