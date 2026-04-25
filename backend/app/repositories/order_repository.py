from typing import Optional, List, Tuple
from datetime import date, datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
from sqlalchemy.orm import joinedload

from app.models.order import Order
from app.models.user import User
from app.repositories.base import BaseRepository


class OrderRepository(BaseRepository[Order, None, None]):
    def __init__(self):
        super().__init__(Order)

    def get_orders(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        order_id: Optional[int] = None,
        order_no: Optional[str] = None,
        user_name: Optional[str] = None,
        product_name: Optional[str] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Tuple[List[Order], int]:
        query = db.query(Order).options(joinedload(Order.user))
        
        if order_id is not None:
            query = query.filter(Order.id == order_id)
        
        if order_no:
            query = query.filter(Order.order_no.ilike(f"%{order_no}%"))
        
        if user_name:
            query = query.join(User).filter(
                User.username.ilike(f"%{user_name}%") | User.nickname.ilike(f"%{user_name}%")
            )
        
        if product_name:
            query = query.filter(Order.product_name.ilike(f"%{product_name}%"))
        
        if min_amount is not None:
            query = query.filter(Order.total_amount >= min_amount)
        
        if max_amount is not None:
            query = query.filter(Order.total_amount <= max_amount)
        
        if status:
            query = query.filter(Order.status == status)
        
        if start_date:
            query = query.filter(Order.created_at >= datetime.combine(start_date, datetime.min.time()))
        
        if end_date:
            query = query.filter(Order.created_at <= datetime.combine(end_date, datetime.max.time()))
        
        total = query.count()
        orders = query.order_by(desc(Order.created_at)).offset(skip).limit(limit).all()
        
        return orders, total

    def get_by_user_id(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None,
        is_reviewed: Optional[bool] = None
    ) -> Tuple[List[Order], int]:
        query = db.query(Order).options(joinedload(Order.user)).filter(Order.user_id == user_id)
        
        if status:
            query = query.filter(Order.status == status)
        
        if is_reviewed is not None:
            query = query.filter(Order.is_reviewed == is_reviewed)
        
        total = query.count()
        orders = query.order_by(desc(Order.created_at)).offset(skip).limit(limit).all()
        
        return orders, total

    def get_order_with_user(self, db: Session, order_id: int) -> Optional[Order]:
        return db.query(Order).options(
            joinedload(Order.user)
        ).filter(Order.id == order_id).first()

    def get_user_order(self, db: Session, order_id: int, user_id: int) -> Optional[Order]:
        return db.query(Order).options(
            joinedload(Order.user)
        ).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()


order_repository = OrderRepository()
