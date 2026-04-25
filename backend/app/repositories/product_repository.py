from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
from sqlalchemy.orm import joinedload

from app.models.product import Product
from app.models.category import Category
from app.repositories.base import BaseRepository


class ProductRepository(BaseRepository[Product, None, None]):
    def __init__(self):
        super().__init__(Product)

    def get_products(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        is_featured: Optional[int] = None,
        category_id: Optional[int] = None,
        is_active: Optional[int] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Product], int]:
        query = db.query(Product).options(joinedload(Product.category))
        
        if is_featured is not None:
            query = query.filter(Product.is_featured == is_featured)
        
        if category_id is not None:
            query = query.filter(Product.category_id == category_id)
        
        if is_active is not None:
            query = query.filter(Product.is_active == is_active)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Product.name.ilike(search_term),
                    Product.description.ilike(search_term)
                )
            )
        
        query = query.filter(Product.stock > 0)
        
        total = query.count()
        products = query.order_by(desc(Product.created_at)).offset(skip).limit(limit).all()
        
        return products, total

    def get_featured_products(
        self,
        db: Session,
        limit: int = 3
    ) -> List[Product]:
        return db.query(Product).options(
            joinedload(Product.category)
        ).filter(
            Product.is_active == 1,
            Product.stock > 0
        ).order_by(
            desc(Product.is_featured),
            desc(Product.created_at)
        ).limit(limit).all()

    def get_product_with_category(
        self,
        db: Session,
        product_id: int
    ) -> Optional[Product]:
        return db.query(Product).options(
            joinedload(Product.category)
        ).filter(Product.id == product_id).first()

    def toggle_featured(
        self,
        db: Session,
        product_id: int
    ) -> Tuple[int, str]:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise ValueError("商品不存在")
        
        product.is_featured = 1 if product.is_featured == 0 else 0
        db.commit()
        
        return product.is_featured, "成功更新精选状态"

    def toggle_active(
        self,
        db: Session,
        product_id: int
    ) -> Tuple[int, str]:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise ValueError("商品不存在")
        
        product.is_active = 1 if product.is_active == 0 else 0
        db.commit()
        
        return product.is_active, "成功更新上架状态"


product_repository = ProductRepository()
