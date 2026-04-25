from typing import Optional, List
from datetime import date
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    get_current_active_admin,
    limiter
)
from app.services import order_service
from app.schemas.order import OrderCreate, OrderUpdate, OrderResponse


router = APIRouter(prefix="/orders", tags=["订单管理"])


@router.get("")
@router.get("/")
@limiter.limit("20/minute")
def get_orders(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    order_id: Optional[int] = Query(None, ge=1),
    order_no: Optional[str] = Query(None),
    user_name: Optional[str] = Query(None),
    product_name: Optional[str] = Query(None),
    min_amount: Optional[float] = Query(None, ge=0),
    max_amount: Optional[float] = Query(None, ge=0),
    status: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    orders, total = order_service.get_orders(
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
    
    return pagination_response(
        data=[OrderResponse(
            id=o.id,
            order_no=o.order_no,
            user_id=o.user_id,
            user_name=o.user.nickname if o.user else o.user.username if o.user else None,
            user_nickname=o.user.nickname if o.user else None,
            product_id=o.product_id,
            product_name=o.product_name,
            product_image=o.product_image,
            product_price=o.product_price,
            quantity=o.quantity,
            total_amount=o.total_amount,
            status=o.status,
            is_reviewed=o.is_reviewed,
            receiver_name=o.receiver_name,
            receiver_phone=o.receiver_phone,
            receiver_address=o.receiver_address,
            paid_at=o.paid_at,
            shipped_at=o.shipped_at,
            completed_at=o.completed_at,
            created_at=o.created_at,
            updated_at=o.updated_at
        ) for o in orders],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/{order_id}")
@limiter.limit("20/minute")
def get_order(
    request: Request,
    order_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    order = order_service.get_by_id(db, order_id)
    
    return success_response(
        data=OrderResponse(
            id=order.id,
            order_no=order.order_no,
            user_id=order.user_id,
            user_name=order.user.nickname if order.user else order.user.username if order.user else None,
            user_nickname=order.user.nickname if order.user else None,
            product_id=order.product_id,
            product_name=order.product_name,
            product_image=order.product_image,
            product_price=order.product_price,
            quantity=order.quantity,
            total_amount=order.total_amount,
            status=order.status,
            is_reviewed=order.is_reviewed,
            receiver_name=order.receiver_name,
            receiver_phone=order.receiver_phone,
            receiver_address=order.receiver_address,
            paid_at=order.paid_at,
            shipped_at=order.shipped_at,
            completed_at=order.completed_at,
            created_at=order.created_at,
            updated_at=order.updated_at
        ),
        message="获取订单详情成功"
    )


@router.put("/{order_id}")
@limiter.limit("20/minute")
def update_order(
    request: Request,
    order_id: int,
    order_data: OrderUpdate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    order = order_service.update_order(db, order_id, order_data)
    
    return success_response(
        data=OrderResponse(
            id=order.id,
            order_no=order.order_no,
            user_id=order.user_id,
            user_name=order.user.nickname if order.user else None,
            user_nickname=order.user.nickname if order.user else None,
            product_id=order.product_id,
            product_name=order.product_name,
            product_image=order.product_image,
            product_price=order.product_price,
            quantity=order.quantity,
            total_amount=order.total_amount,
            status=order.status,
            is_reviewed=order.is_reviewed,
            receiver_name=order.receiver_name,
            receiver_phone=order.receiver_phone,
            receiver_address=order.receiver_address,
            paid_at=order.paid_at,
            shipped_at=order.shipped_at,
            completed_at=order.completed_at,
            created_at=order.created_at,
            updated_at=order.updated_at
        ),
        message="更新订单成功"
    )


@router.post("/{order_id}/ship")
@limiter.limit("20/minute")
def ship_order(
    request: Request,
    order_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    result = order_service.ship_order(db, order_id)
    
    return success_response(
        data=result,
        message="订单已发货"
    )


@router.post("/{order_id}/cancel")
@limiter.limit("20/minute")
def cancel_order(
    request: Request,
    order_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    result = order_service.cancel_order(db, order_id)
    
    return success_response(
        data=result,
        message="订单已取消"
    )


@router.post("/create", status_code=201)
@limiter.limit("20/minute")
def create_user_order(
    request: Request,
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = order_service.create_order(db, order_data, current_user.id)
    
    return success_response(
        data=OrderResponse(
            id=order.id,
            order_no=order.order_no,
            user_id=order.user_id,
            user_name=order.user.nickname if order.user else None,
            user_nickname=order.user.nickname if order.user else None,
            product_id=order.product_id,
            product_name=order.product_name,
            product_image=order.product_image,
            product_price=order.product_price,
            quantity=order.quantity,
            total_amount=order.total_amount,
            status=order.status,
            is_reviewed=order.is_reviewed,
            receiver_name=order.receiver_name,
            receiver_phone=order.receiver_phone,
            receiver_address=order.receiver_address,
            paid_at=order.paid_at,
            shipped_at=order.shipped_at,
            completed_at=order.completed_at,
            created_at=order.created_at,
            updated_at=order.updated_at
        ),
        message="创建订单成功",
        status_code=201
    )


@router.get("/my/list")
@limiter.limit("20/minute")
def get_my_orders(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    is_reviewed: Optional[bool] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders, total = order_service.get_user_orders(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status,
        is_reviewed=is_reviewed
    )
    
    return pagination_response(
        data=[OrderResponse(
            id=o.id,
            order_no=o.order_no,
            user_id=o.user_id,
            user_name=o.user.nickname if o.user else None,
            user_nickname=o.user.nickname if o.user else None,
            product_id=o.product_id,
            product_name=o.product_name,
            product_image=o.product_image,
            product_price=o.product_price,
            quantity=o.quantity,
            total_amount=o.total_amount,
            status=o.status,
            is_reviewed=o.is_reviewed,
            receiver_name=o.receiver_name,
            receiver_phone=o.receiver_phone,
            receiver_address=o.receiver_address,
            paid_at=o.paid_at,
            shipped_at=o.shipped_at,
            completed_at=o.completed_at,
            created_at=o.created_at,
            updated_at=o.updated_at
        ) for o in orders],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/my/{order_id}")
@limiter.limit("20/minute")
def get_my_order(
    request: Request,
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = order_service.get_user_order(db, order_id, current_user.id)
    
    return success_response(
        data=OrderResponse(
            id=order.id,
            order_no=order.order_no,
            user_id=order.user_id,
            user_name=order.user.nickname if order.user else None,
            user_nickname=order.user.nickname if order.user else None,
            product_id=order.product_id,
            product_name=order.product_name,
            product_image=order.product_image,
            product_price=order.product_price,
            quantity=order.quantity,
            total_amount=order.total_amount,
            status=order.status,
            is_reviewed=order.is_reviewed,
            receiver_name=order.receiver_name,
            receiver_phone=order.receiver_phone,
            receiver_address=order.receiver_address,
            paid_at=order.paid_at,
            shipped_at=order.shipped_at,
            completed_at=order.completed_at,
            created_at=order.created_at,
            updated_at=order.updated_at
        ),
        message="获取订单详情成功"
    )


@router.post("/my/{order_id}/cancel")
@limiter.limit("20/minute")
def cancel_my_order(
    request: Request,
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = order_service.cancel_user_order(db, order_id, current_user.id)
    
    return success_response(
        data=result,
        message="订单已取消"
    )


@router.post("/my/{order_id}/pay")
@limiter.limit("20/minute")
def pay_my_order(
    request: Request,
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = order_service.pay_order(db, order_id, current_user.id)
    
    return success_response(
        data=result,
        message="支付成功"
    )


@router.post("/my/{order_id}/confirm")
@limiter.limit("20/minute")
def confirm_my_order(
    request: Request,
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = order_service.confirm_order(db, order_id, current_user.id)
    
    return success_response(
        data=result,
        message="订单已确认收货"
    )
