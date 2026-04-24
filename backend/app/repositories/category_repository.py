from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.category import Category
from app.repositories.base import BaseRepository


class CategoryRepository(BaseRepository[Category, None, None]):
    def __init__(self):
        super().__init__(Category)

    def get_all(self, db: Session) -> List[Category]:
        return db.query(Category).order_by(Category.id).all()

    def get_by_name(self, db: Session, name: str) -> Optional[Category]:
        return db.query(Category).filter(Category.name == name).first()


category_repository = CategoryRepository()
