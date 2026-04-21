from typing import Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.user import User
from app.models.pet import Pet
from app.models.product import Product
from app.models.order import Order


class StatsService:
    def get_basic_stats(self, db: Session) -> Dict[str, Any]:
        user_count = db.query(func.count(User.id)).scalar()
        pet_count = db.query(func.count(Pet.id)).scalar()
        product_count = db.query(func.count(Product.id)).scalar()
        order_count = db.query(func.count(Order.id)).scalar()
        
        return {
            "user_count": user_count or 0,
            "pet_count": pet_count or 0,
            "product_count": product_count or 0,
            "order_count": order_count or 0
        }

    def get_summary_stats(self, db: Session) -> Dict[str, Any]:
        user_count = db.query(func.count(User.id)).scalar()
        pet_count = db.query(func.count(Pet.id)).scalar()
        product_count = db.query(func.count(Product.id)).scalar()
        order_count = db.query(func.count(Order.id)).scalar()
        
        featured_pet_count = db.query(func.count(Pet.id)).filter(
            Pet.is_featured == 1
        ).scalar()
        
        featured_product_count = db.query(func.count(Product.id)).filter(
            Product.is_featured == 1,
            Product.is_active == 1
        ).scalar()
        
        pending_order_count = db.query(func.count(Order.id)).filter(
            Order.status == "pending"
        ).scalar()
        
        paid_order_count = db.query(func.count(Order.id)).filter(
            Order.status == "paid"
        ).scalar()
        
        return {
            "total_users": user_count or 0,
            "total_pets": pet_count or 0,
            "total_products": product_count or 0,
            "total_orders": order_count or 0,
            "featured_pets": featured_pet_count or 0,
            "featured_products": featured_product_count or 0,
            "pending_orders": pending_order_count or 0,
            "paid_orders": paid_order_count or 0
        }


stats_service = StatsService()
