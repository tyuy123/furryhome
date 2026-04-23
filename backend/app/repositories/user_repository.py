from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User, None, None]):
    def __init__(self):
        super().__init__(User)

    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username).first()

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def get_by_phone(self, db: Session, phone: str) -> Optional[User]:
        return db.query(User).filter(User.phone == phone).first()

    def get_by_username_or_email(
        self,
        db: Session,
        username: str,
        email: str
    ) -> Optional[User]:
        return db.query(User).filter(
            or_(User.username == username, User.email == email)
        ).first()

    def search_users(
        self,
        db: Session,
        keyword: Optional[str] = None,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 20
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
        
        return query.order_by(desc(User.created_at)).offset(skip).limit(limit).all()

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


user_repository = UserRepository()
