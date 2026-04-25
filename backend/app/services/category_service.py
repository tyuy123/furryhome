from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories import category_repository
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.core.exceptions import (
    NotFoundException,
    ConflictException,
    BadRequestException
)


class CategoryService:
    def get_by_id(self, db: Session, category_id: int) -> Optional[Category]:
        category = category_repository.get(db, id=category_id)
        if not category:
            raise NotFoundException("分类不存在")
        return category

    def get_all(self, db: Session) -> List[Category]:
        return category_repository.get_all(db)

    def create_category(
        self,
        db: Session,
        category_data: CategoryCreate
    ) -> Category:
        existing_category = category_repository.get_by_name(db, category_data.name)
        if existing_category:
            raise BadRequestException("分类名称已存在")
        
        category = Category(
            name=category_data.name,
            description=category_data.description
        )
        
        db.add(category)
        db.commit()
        db.refresh(category)
        
        return category

    def update_category(
        self,
        db: Session,
        category_id: int,
        category_data: CategoryUpdate
    ) -> Category:
        category = self.get_by_id(db, category_id)
        
        if category_data.name and category_data.name != category.name:
            existing_category = category_repository.get_by_name(db, category_data.name)
            if existing_category:
                raise BadRequestException("分类名称已存在")
        
        update_data = category_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(category, key, value)
        
        db.commit()
        db.refresh(category)
        
        return category

    def delete_category(self, db: Session, category_id: int) -> None:
        category = self.get_by_id(db, category_id)
        
        db.delete(category)
        db.commit()


category_service = CategoryService()
