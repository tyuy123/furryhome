from typing import Optional, List
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc

from app.database import get_db
from app.models import User, Product, Order
from app.schemas.order import OrderResponse, OrderUpdate, OrderCreate
from app.routers.auth import get_current_user, get_current_active_admin

router = APIRouter(prefix="/orders", tags=["订单管理"], redirect_slashes=False)


@router.get("", response_model=List[OrderResponse])
@router.get("/", response_model=List[OrderResponse])
def get_orders(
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
    
    orders = query.order_by(desc(Order.created_at)).offset(skip).limit(limit).all()
    
    result = []
    for order in orders:
        order_data = OrderResponse(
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
            receiver_name=order.receiver_name,
            receiver_phone=order.receiver_phone,
            receiver_address=order.receiver_address,
            paid_at=order.paid_at,
            shipped_at=order.shipped_at,
            completed_at=order.completed_at,
            created_at=order.created_at,
            updated_at=order.updated_at
        )
        result.append(order_data)
    
    return result


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    order = db.query(Order).options(joinedload(Order.user)).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    order_data = OrderResponse(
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
        receiver_name=order.receiver_name,
        receiver_phone=order.receiver_phone,
        receiver_address=order.receiver_address,
        paid_at=order.paid_at,
        shipped_at=order.shipped_at,
        completed_at=order.completed_at,
        created_at=order.created_at,
        updated_at=order.updated_at
    )
    return order_data


@router.put("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_data: OrderUpdate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    update_data = order_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if value is not None:
            setattr(order, key, value)
    
    db.commit()
    db.refresh(order)
    
    order_with_user = db.query(Order).options(joinedload(Order.user)).filter(Order.id == order.id).first()
    
    result = OrderResponse(
        id=order_with_user.id,
        order_no=order_with_user.order_no,
        user_id=order_with_user.user_id,
        user_name=order_with_user.user.nickname if order_with_user.user else None,
        user_nickname=order_with_user.user.nickname if order_with_user.user else None,
        product_id=order_with_user.product_id,
        product_name=order_with_user.product_name,
        product_image=order_with_user.product_image,
        product_price=order_with_user.product_price,
        quantity=order_with_user.quantity,
        total_amount=order_with_user.total_amount,
        status=order_with_user.status,
        receiver_name=order_with_user.receiver_name,
        receiver_phone=order_with_user.receiver_phone,
        receiver_address=order_with_user.receiver_address,
        paid_at=order_with_user.paid_at,
        shipped_at=order_with_user.shipped_at,
        completed_at=order_with_user.completed_at,
        created_at=order_with_user.created_at,
        updated_at=order_with_user.updated_at
    )
    return result


@router.post("/{order_id}/ship")
def ship_order(
    order_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能对已付款的订单进行发货"
        )
    
    order.status = "shipped"
    order.shipped_at = datetime.utcnow()
    
    db.commit()
    
    return {
        "status": order.status,
        "message": "订单已发货"
    }


@router.post("/{order_id}/cancel")
def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能取消待付款的订单"
        )
    
    order.status = "cancelled"
    db.commit()
    
    return {
        "status": order.status,
        "message": "订单已取消"
    }


@router.post("/create", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_user_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == order_data.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    if product.stock < order_data.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"库存不足，当前库存：{product.stock}"
        )
    
    import time
    timestamp = int(time.time())
    order_no = f"FH{timestamp}{current_user.id:04d}"
    
    total_amount = product.price * order_data.quantity
    
    new_order = Order(
        order_no=order_no,
        user_id=current_user.id,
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
    
    order_with_user = db.query(Order).options(joinedload(Order.user)).filter(Order.id == new_order.id).first()
    
    result = OrderResponse(
        id=order_with_user.id,
        order_no=order_with_user.order_no,
        user_id=order_with_user.user_id,
        user_name=order_with_user.user.nickname if order_with_user.user else None,
        user_nickname=order_with_user.user.nickname if order_with_user.user else None,
        product_id=order_with_user.product_id,
        product_name=order_with_user.product_name,
        product_image=order_with_user.product_image,
        product_price=order_with_user.product_price,
        quantity=order_with_user.quantity,
        total_amount=order_with_user.total_amount,
        status=order_with_user.status,
        receiver_name=order_with_user.receiver_name,
        receiver_phone=order_with_user.receiver_phone,
        receiver_address=order_with_user.receiver_address,
        paid_at=order_with_user.paid_at,
        shipped_at=order_with_user.shipped_at,
        completed_at=order_with_user.completed_at,
        created_at=order_with_user.created_at,
        updated_at=order_with_user.updated_at
    )
    return result


@router.get("/my/list", response_model=List[OrderResponse])
def get_my_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Order).options(joinedload(Order.user)).filter(Order.user_id == current_user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    orders = query.order_by(desc(Order.created_at)).offset(skip).limit(limit).all()
    
    result = []
    for order in orders:
        order_data = OrderResponse(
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
            receiver_name=order.receiver_name,
            receiver_phone=order.receiver_phone,
            receiver_address=order.receiver_address,
            paid_at=order.paid_at,
            shipped_at=order.shipped_at,
            completed_at=order.completed_at,
            created_at=order.created_at,
            updated_at=order.updated_at
        )
        result.append(order_data)
    
    return result


@router.get("/my/{order_id}", response_model=OrderResponse)
def get_my_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).options(joinedload(Order.user)).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    order_data = OrderResponse(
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
        receiver_name=order.receiver_name,
        receiver_phone=order.receiver_phone,
        receiver_address=order.receiver_address,
        paid_at=order.paid_at,
        shipped_at=order.shipped_at,
        completed_at=order.completed_at,
        created_at=order.created_at,
        updated_at=order.updated_at
    )
    return order_data


@router.post("/my/{order_id}/cancel")
def cancel_my_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能取消待付款的订单"
        )
    
    product = db.query(Product).filter(Product.id == order.product_id).first()
    if product:
        product.stock += order.quantity
    
    order.status = "cancelled"
    db.commit()
    
    return {
        "status": order.status,
        "message": "订单已取消"
    }


@router.post("/my/{order_id}/pay")
def pay_my_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能支付待付款的订单"
        )
    
    order.status = "paid"
    order.paid_at = datetime.utcnow()
    db.commit()
    
    return {
        "status": order.status,
        "message": "支付成功"
    }


@router.post("/my/{order_id}/confirm")
def confirm_my_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != "shipped":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能确认已发货的订单"
        )
    
    order.status = "completed"
    order.completed_at = datetime.utcnow()
    db.commit()
    
    return {
        "status": order.status,
        "message": "订单已确认收货"
    }
