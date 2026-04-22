from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models import User
from app.schemas import UserCreate, UserUpdate, UserResponse
from app.repositories import user_repository
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.exceptions import (
    BadRequestException,
    NotFoundException,
    ForbiddenException,
    ConflictException
)


class UserService:
    def get_by_id(self, db: Session, user_id: int) -> Optional[User]:
        return user_repository.get(db, id=user_id)

    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username).first()

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def get_users(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        keyword: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[User]:
        query = db.query(User)
        
        if keyword:
            query = query.filter(
                or_(
                    User.username.contains(keyword),
                    User.email.contains(keyword),
                    User.nickname.contains(keyword)
                )
            )
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        return query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()

    def count_users(
        self,
        db: Session,
        keyword: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> int:
        query = db.query(User)
        
        if keyword:
            query = query.filter(
                or_(
                    User.username.contains(keyword),
                    User.email.contains(keyword),
                    User.nickname.contains(keyword)
                )
            )
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        return query.count()

    def register(self, db: Session, user_data: UserCreate) -> User:
        if self.get_by_username(db, user_data.username):
            raise ConflictException("用户名已存在")
        
        if self.get_by_email(db, user_data.email):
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
        user = self.get_by_username(db, username)
        
        if not user or not verify_password(password, user.password_hash):
            raise BadRequestException("用户名或密码错误")
        
        if not user.is_active:
            raise ForbiddenException("用户已被禁用")
        
        access_token = create_access_token(subject=user.id)
        return access_token

    def update_user(
        self,
        db: Session,
        user_id: int,
        user_data: UserUpdate
    ) -> User:
        user = self.get_by_id(db, user_id)
        if not user:
            raise NotFoundException("用户不存在")
        
        update_data = user_data.model_dump(exclude_unset=True)
        
        if 'username' in update_data and update_data['username'] != user.username:
            if self.get_by_username(db, update_data['username']):
                raise ConflictException("用户名已存在")
        
        if 'email' in update_data and update_data['email'] != user.email:
            if self.get_by_email(db, update_data['email']):
                raise ConflictException("邮箱已存在")
        
        for key, value in update_data.items():
            if value is not None:
                setattr(user, key, value)
        
        db.commit()
        db.refresh(user)
        
        return user

    def change_password(
        self,
        db: Session,
        user: User,
        old_password: str,
        new_password: str
    ) -> None:
        if not verify_password(old_password, user.password_hash):
            raise BadRequestException("原密码错误")
        
        if len(new_password) < 6:
            raise BadRequestException("新密码长度不能少于6位")
        
        user.password_hash = get_password_hash(new_password)
        db.commit()

    def toggle_active(self, db: Session, user_id: int, current_user: User) -> bool:
        user = self.get_by_id(db, user_id)
        if not user:
            raise NotFoundException("用户不存在")
        
        if user.is_admin and not user.is_active:
            raise ForbiddenException("不能禁用管理员账户")
        
        user.is_active = not user.is_active
        db.commit()
        
        return user.is_active

    def delete_user(self, db: Session, user_id: int) -> None:
        user = self.get_by_id(db, user_id)
        if not user:
            raise NotFoundException("用户不存在")
        
        if user.is_admin:
            raise ForbiddenException("不能删除管理员账户")
        
        db.delete(user)
        db.commit()


user_service = UserService()
