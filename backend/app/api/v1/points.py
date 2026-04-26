from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    limiter
)
from app.core.exceptions import BadRequestException, NotFoundException, ForbiddenException
from app.models import User
from app.services import points_service
from app.schemas.points import (
    CheckInStatus,
    CheckInResponse,
    PointsRecordResponse,
    PointsProductResponse,
    PointsOrderCreate,
    PointsOrderResponse
)

router = APIRouter(prefix="/points", tags=["积分系统"])


@router.get("/check-in/status")
@limiter.limit("30/minute")
def get_check_in_status(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    status = points_service.get_check_in_status(db, current_user.id)
    return success_response(
        data=CheckInStatus(**status),
        message="获取签到状态成功"
    )


@router.post("/check-in")
@limiter.limit("5/minute")
def check_in(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    success, message, record = points_service.check_in(db, current_user.id)
    
    if not success:
        raise BadRequestException(message)
    
    return success_response(
        data={
            "record": CheckInResponse.model_validate(record) if record else None,
            "status": points_service.get_check_in_status(db, current_user.id)
        },
        message=message
    )


@router.get("/records")
@limiter.limit("30/minute")
def get_points_records(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    records, total = points_service.get_points_records(db, current_user.id, page, page_size)
    
    return pagination_response(
        data=[PointsRecordResponse.model_validate(r) for r in records],
        total=total,
        page=page,
        page_size=page_size,
        message="获取积分记录成功"
    )


@router.get("/products")
@limiter.limit("60/minute")
def get_products(
    request: Request,
    category: Optional[str] = Query(None, description="分类"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    products, total = points_service.get_products(db, category, page, page_size)
    
    return pagination_response(
        data=[PointsProductResponse.model_validate(p) for p in products],
        total=total,
        page=page,
        page_size=page_size,
        message="获取积分商品成功"
    )


@router.get("/products/{product_id}")
@limiter.limit("60/minute")
def get_product_detail(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db)
):
    product = points_service.get_product(db, product_id)
    
    if not product:
        raise NotFoundException("商品不存在或已下架")
    
    return success_response(
        data=PointsProductResponse.model_validate(product),
        message="获取商品详情成功"
    )


@router.post("/exchange")
@limiter.limit("10/minute")
def exchange_product(
    request: Request,
    data: PointsOrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    success, message, order = points_service.exchange_product(
        db,
        current_user.id,
        data.product_id,
        data.quantity,
        data.contact_name,
        data.contact_phone,
        data.address,
        data.remark
    )
    
    if not success:
        raise BadRequestException(message)
    
    return success_response(
        data={
            "order_id": order.id if order else None,
            "order_no": order.order_no if order else None
        },
        message=message
    )


@router.get("/orders")
@limiter.limit("30/minute")
def get_my_orders(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders, total = points_service.get_user_orders(db, current_user.id, page, page_size)
    
    order_list = []
    for order in orders:
        order_data = {
            "id": order.id,
            "order_no": order.order_no,
            "user_id": order.user_id,
            "product_id": order.product_id,
            "product_name": order.product.name if order.product else None,
            "product_image": order.product.image_url if order.product else None,
            "points_spent": order.points_spent,
            "quantity": order.quantity,
            "status": order.status,
            "contact_name": order.contact_name,
            "contact_phone": order.contact_phone,
            "address": order.address,
            "remark": order.remark,
            "created_at": order.created_at,
            "updated_at": order.updated_at
        }
        order_list.append(order_data)
    
    return pagination_response(
        data=order_list,
        total=total,
        page=page,
        page_size=page_size,
        message="获取兑换记录成功"
    )
