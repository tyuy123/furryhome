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
from app.services import review_service
from app.schemas.review import (
    ReviewCreate, ReviewResponse, ProductRatingStats
)

router = APIRouter(prefix="/reviews", tags=["评价系统"])


@router.get("/pending")
@limiter.limit("30/minute")
def get_pending_reviews(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders, total = review_service.get_user_pending_reviews(db, current_user.id, page, page_size)
    
    order_list = []
    for order in orders:
        order_data = {
            "id": order.id,
            "order_no": order.order_no,
            "product_id": order.product_id,
            "product_name": order.product_name,
            "product_image": order.product_image,
            "product_price": float(order.product_price) if order.product_price else 0,
            "quantity": order.quantity,
            "total_amount": float(order.total_amount) if order.total_amount else 0,
            "status": order.status,
            "is_reviewed": order.is_reviewed,
            "completed_at": order.completed_at,
            "created_at": order.created_at
        }
        order_list.append(order_data)
    
    return pagination_response(
        data=order_list,
        total=total,
        page=page,
        page_size=page_size,
        message="获取待评价订单成功"
    )


@router.get("/product/{product_id}")
@limiter.limit("60/minute")
def get_product_reviews(
    request: Request,
    product_id: int,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    reviews, total = review_service.get_product_reviews(db, product_id, page, page_size)
    
    review_list = []
    for review in reviews:
        review_data = {
            "id": review.id,
            "order_id": review.order_id,
            "product_id": review.product_id,
            "user_id": review.user_id,
            "rating": review.rating,
            "content": review.content,
            "images": review.images,
            "is_anonymous": review.is_anonymous,
            "like_count": review.like_count,
            "reply_count": review.reply_count,
            "is_visible": review.is_visible,
            "created_at": review.created_at,
            "updated_at": review.updated_at,
            "user_nickname": "匿名用户" if review.is_anonymous else (review.user.nickname or review.user.username) if review.user else "匿名用户",
            "user_avatar": None if review.is_anonymous else review.user.avatar_url if review.user else None
        }
        review_list.append(review_data)
    
    return pagination_response(
        data=review_list,
        total=total,
        page=page,
        page_size=page_size,
        message="获取商品评价成功"
    )


@router.get("/product/{product_id}/stats")
@limiter.limit("60/minute")
def get_product_rating_stats(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db)
):
    stats = review_service.get_product_rating_stats(db, product_id)
    
    return success_response(
        data=ProductRatingStats(**stats),
        message="获取商品评分统计成功"
    )


@router.get("/my")
@limiter.limit("30/minute")
def get_my_reviews(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    reviews, total = review_service.get_user_reviews(db, current_user.id, page, page_size)
    
    review_list = []
    for review in reviews:
        review_data = {
            "id": review.id,
            "order_id": review.order_id,
            "product_id": review.product_id,
            "user_id": review.user_id,
            "rating": review.rating,
            "content": review.content,
            "images": review.images,
            "is_anonymous": review.is_anonymous,
            "like_count": review.like_count,
            "reply_count": review.reply_count,
            "is_visible": review.is_visible,
            "created_at": review.created_at,
            "updated_at": review.updated_at,
            "product_name": review.product.name if review.product else None,
            "product_image": review.product.image_url if review.product else None
        }
        review_list.append(review_data)
    
    return pagination_response(
        data=review_list,
        total=total,
        page=page,
        page_size=page_size,
        message="获取我的评价成功"
    )


@router.get("/order/{order_id}")
@limiter.limit("30/minute")
def get_order_review(
    request: Request,
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    review = review_service.get_review_by_order_id(db, order_id, current_user.id)
    
    if not review:
        raise NotFoundException("该订单暂无评价")
    
    review_data = {
        "id": review.id,
        "order_id": review.order_id,
        "product_id": review.product_id,
        "user_id": review.user_id,
        "rating": review.rating,
        "content": review.content,
        "images": review.images,
        "is_anonymous": review.is_anonymous,
        "created_at": review.created_at
    }
    
    return success_response(
        data=review_data,
        message="获取订单评价成功"
    )


@router.post("")
@limiter.limit("10/minute")
def create_review(
    request: Request,
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    success, message, review = review_service.create_review(
        db,
        current_user.id,
        data.order_id,
        data.rating,
        data.content or "",
        data.images or "",
        data.is_anonymous
    )
    
    if not success:
        raise BadRequestException(message)
    
    return success_response(
        data={
            "id": review.id if review else None,
            "rating": review.rating if review else data.rating
        },
        message=message
    )


@router.get("/check")
@limiter.limit("30/minute")
def check_can_review(
    request: Request,
    order_id: int = Query(..., description="订单ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    can_review, message = review_service.can_review_order(db, current_user.id, order_id)
    
    return success_response(
        data={
            "can_review": can_review,
            "message": message
        },
        message="检查评价权限成功"
    )
