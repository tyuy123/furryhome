from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from app.models.product import Product
from app.models.category import Category
from app.repositories import product_repository, category_repository
from app.schemas.product import ProductCreate, ProductUpdate
from app.core.exceptions import (
    NotFoundException,
    BadRequestException
)


class ProductService:
    def get_by_id(self, db: Session, product_id: int) -> Optional[Product]:
        product = product_repository.get_product_with_category(db, product_id=product_id)
        if not product:
            raise NotFoundException("商品不存在")
        return product

    def get_active_by_id(self, db: Session, product_id: int) -> Optional[Product]:
        product = self.get_by_id(db, product_id)
        if not product.is_active:
            raise NotFoundException("商品不存在")
        return product

    def get_products(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        category_id: Optional[int] = None,
        is_active: Optional[int] = None,
        search: Optional[str] = None
    ) -> List[Product]:
        products, _ = product_repository.get_products(
            db,
            skip=skip,
            limit=limit,
            is_featured=is_featured,
            category_id=category_id,
            is_active=is_active,
            search=search
        )
        return products

    def get_products_with_count(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        category_id: Optional[int] = None,
        is_active: Optional[int] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Product], int]:
        return product_repository.get_products(
            db,
            skip=skip,
            limit=limit,
            is_featured=is_featured,
            category_id=category_id,
            is_active=is_active,
            search=search
        )

    def get_featured_products(self, db: Session, limit: int = 3) -> List[Product]:
        return product_repository.get_featured_products(db, limit=limit)

    def create_product(
        self,
        db: Session,
        product_data: ProductCreate
    ) -> Product:
        if product_data.category_id:
            category = category_repository.get(db, id=product_data.category_id)
            if not category:
                raise BadRequestException(f"分类 ID '{product_data.category_id}' 不存在")
        
        product = Product(
            name=product_data.name,
            image_url=product_data.image_url,
            description=product_data.description,
            price=product_data.price,
            original_price=product_data.original_price,
            stock=product_data.stock,
            category_id=product_data.category_id,
            is_featured=product_data.is_featured,
            is_active=product_data.is_active,
            sales_count=0
        )
        
        db.add(product)
        db.commit()
        db.refresh(product)
        
        return self.get_by_id(db, product.id)

    def update_product(
        self,
        db: Session,
        product_id: int,
        product_data: ProductUpdate
    ) -> Product:
        product = self.get_by_id(db, product_id)
        
        update_data = product_data.model_dump(exclude_unset=True)
        
        if 'category_id' in update_data and update_data['category_id']:
            category = category_repository.get(db, id=update_data['category_id'])
            if not category:
                raise BadRequestException(f"分类 ID '{update_data['category_id']}' 不存在")
        
        for key, value in update_data.items():
            setattr(product, key, value)
        
        db.commit()
        
        return self.get_by_id(db, product.id)

    def delete_product(self, db: Session, product_id: int) -> None:
        product = self.get_by_id(db, product_id)
        
        db.delete(product)
        db.commit()

    def toggle_featured(self, db: Session, product_id: int) -> Dict[str, Any]:
        product = self.get_by_id(db, product_id)
        
        product.is_featured = 1 if product.is_featured == 0 else 0
        db.commit()
        
        return {
            "is_featured": product.is_featured,
            "message": "成功更新精选状态"
        }

    def toggle_active(self, db: Session, product_id: int) -> Dict[str, Any]:
        product = self.get_by_id(db, product_id)
        
        product.is_active = 1 if product.is_active == 0 else 0
        db.commit()
        
        return {
            "is_active": product.is_active,
            "message": "成功更新上架状态"
        }


product_service = ProductService()
