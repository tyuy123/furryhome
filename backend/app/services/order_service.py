from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, date
import time
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from app.models.order import Order
from app.models.product import Product
from app.models.user import User
from app.repositories import order_repository, product_repository
from app.schemas.order import OrderCreate, OrderUpdate
from app.core.exceptions import (
    NotFoundException,
    BadRequestException,
    ForbiddenException
)


class OrderService:
    def get_by_id(self, db: Session, order_id: int) -> Optional[Order]:
        order = order_repository.get_order_with_user(db, order_id)
        if not order:
            raise NotFoundException("订单不存在")
        return order

    def get_user_order(self, db: Session, order_id: int, user_id: int) -> Optional[Order]:
        order = order_repository.get_user_order(db, order_id, user_id)
        if not order:
            raise NotFoundException("订单不存在")
        return order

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
        return order_repository.get_orders(
            db,
            skip=skip,
            limit=limit,
            order_id=order_id,
            order_no=order_no,
            user_name=user_name,
            product_name=product_name,
            min_amount=min_amount,
            max_amount=max_amount,
            status=status,
            start_date=start_date,
            end_date=end_date
        )

    def get_user_orders(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None,
        is_reviewed: Optional[bool] = None
    ) -> Tuple[List[Order], int]:
        return order_repository.get_by_user_id(
            db,
            user_id=user_id,
            skip=skip,
            limit=limit,
            status=status,
            is_reviewed=is_reviewed
        )

    def create_order(
        self,
        db: Session,
        order_data: OrderCreate,
        user_id: int
    ) -> Order:
        product = product_repository.get(db, id=order_data.product_id)
        if not product:
            raise NotFoundException("商品不存在")
        
        if product.stock < order_data.quantity:
            raise BadRequestException(f"库存不足，当前库存：{product.stock}")
        
        timestamp = int(time.time())
        order_no = f"FH{timestamp}{user_id:04d}"
        
        total_amount = product.price * order_data.quantity
        
        new_order = Order(
            order_no=order_no,
            user_id=user_id,
            product_id=product.id,
            product_name=product.name,
            product_image=product.image_url,
            product_price=product.price,
            quantity=order_data.quantity,
            total_amount=total_amount,
            status="pending",
            receiver_name=order_data.receiver_name,
            receiver_phone=order_data.receiver_phone,
            receiver_address=order_data.receiver_address
        )
        
        product.stock -= order_data.quantity
        product.sales_count = (product.sales_count or 0) + order_data.quantity
        
        db.add(new_order)
        db.commit()
        db.refresh(new_order)
        
        return self.get_by_id(db, new_order.id)

    def update_order(
        self,
        db: Session,
        order_id: int,
        order_data: OrderUpdate
    ) -> Order:
        order = self.get_by_id(db, order_id)
        
        update_data = order_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None:
                setattr(order, key, value)
        
        db.commit()
        
        return self.get_by_id(db, order.id)

    def ship_order(self, db: Session, order_id: int) -> Dict[str, Any]:
        order = self.get_by_id(db, order_id)
        
        if order.status != "paid":
            raise BadRequestException("只能对已付款的订单进行发货")
        
        order.status = "shipped"
        order.shipped_at = datetime.utcnow()
        
        db.commit()
        
        return {
            "status": order.status,
            "message": "订单已发货"
        }

    def cancel_order(self, db: Session, order_id: int) -> Dict[str, Any]:
        order = self.get_by_id(db, order_id)
        
        if order.status != "pending":
            raise BadRequestException("只能取消待付款的订单")
        
        order.status = "cancelled"
        db.commit()
        
        return {
            "status": order.status,
            "message": "订单已取消"
        }

    def cancel_user_order(
        self,
        db: Session,
        order_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        order = self.get_user_order(db, order_id, user_id)
        
        if order.status != "pending":
            raise BadRequestException("只能取消待付款的订单")
        
        product = product_repository.get(db, id=order.product_id)
        if product:
            product.stock += order.quantity
        
        order.status = "cancelled"
        db.commit()
        
        return {
            "status": order.status,
            "message": "订单已取消"
        }

    def pay_order(
        self,
        db: Session,
        order_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        order = self.get_user_order(db, order_id, user_id)
        
        if order.status != "pending":
            raise BadRequestException("只能支付待付款的订单")
        
        order.status = "paid"
        order.paid_at = datetime.utcnow()
        db.commit()
        
        return {
            "status": order.status,
            "message": "支付成功"
        }

    def confirm_order(
        self,
        db: Session,
        order_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        order = self.get_user_order(db, order_id, user_id)
        
        if order.status != "shipped":
            raise BadRequestException("只能确认已发货的订单")
        
        order.status = "completed"
        order.completed_at = datetime.utcnow()
        db.commit()
        
        return {
            "status": order.status,
            "message": "订单已确认收货"
        }


order_service = OrderService()
