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
from app.routers.auth import get_current_active_admin
from app.services import review_service
from app.schemas.review import (
    ReviewCreate, FollowReviewCreate, ReviewResponse, ProductRatingStats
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
            "images": review.images.split(",") if review.images else [],
            "is_anonymous": review.is_anonymous,
            "like_count": review.like_count,
            "reply_count": review.reply_count,
            "is_visible": review.is_visible,
            "created_at": review.created_at,
            "updated_at": review.updated_at,
            "user_nickname": "匿名用户" if review.is_anonymous else (review.user.nickname or review.user.username) if review.user else "匿名用户",
            "user_avatar": None if review.is_anonymous else review.user.avatar_url if review.user else None,
            "follow_content": review.follow_content,
            "follow_images": review.follow_images.split(",") if review.follow_images else [],
            "follow_created_at": review.follow_created_at,
            "has_follow": review.has_follow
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
            "images": review.images.split(",") if review.images else [],
            "is_anonymous": review.is_anonymous,
            "like_count": review.like_count,
            "reply_count": review.reply_count,
            "is_visible": review.is_visible,
            "created_at": review.created_at,
            "updated_at": review.updated_at,
            "product_name": review.product.name if review.product else None,
            "product_image": review.product.image_url if review.product else None,
            "follow_content": review.follow_content,
            "follow_images": review.follow_images.split(",") if review.follow_images else [],
            "follow_created_at": review.follow_created_at,
            "has_follow": review.has_follow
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
        "images": review.images.split(",") if review.images else [],
        "is_anonymous": review.is_anonymous,
        "created_at": review.created_at,
        "follow_content": review.follow_content,
        "follow_images": review.follow_images.split(",") if review.follow_images else [],
        "follow_created_at": review.follow_created_at,
        "has_follow": review.has_follow
    }
    
    return success_response(
        data=review_data,
        message="获取订单评价成功"
    )


@router.get("/check-follow")
@limiter.limit("30/minute")
def check_can_follow_review(
    request: Request,
    review_id: int = Query(..., description="评价ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    can_follow, message, review = review_service.can_follow_review(db, current_user.id, review_id)
    
    return success_response(
        data={
            "can_follow": can_follow,
            "message": message,
            "has_follow": review.has_follow if review else False
        },
        message="检查追评权限成功"
    )


@router.post("/follow")
@limiter.limit("10/minute")
def create_follow_review(
    request: Request,
    data: FollowReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    success, message, review = review_service.create_follow_review(
        db,
        current_user.id,
        data.review_id,
        data.content or "",
        data.images or ""
    )
    
    if not success:
        raise BadRequestException(message)
    
    return success_response(
        data={
            "id": review.id if review else None,
            "has_follow": review.has_follow if review else True
        },
        message=message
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


@router.get("")
@router.get("/")
def get_admin_reviews(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    product_id: Optional[int] = Query(None, ge=1),
    user_name: Optional[str] = Query(None),
    rating: Optional[int] = Query(None, ge=1, le=5),
    is_visible: Optional[bool] = Query(None),
    is_deleted: bool = Query(False),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    reviews, total = review_service.get_admin_reviews(
        db,
        skip=skip,
        limit=limit,
        product_id=product_id,
        user_name=user_name,
        rating=rating,
        is_visible=is_visible,
        is_deleted=is_deleted
    )
    
    return pagination_response(
        data=[{
            "id": r.id,
            "order_id": r.order_id,
            "product_id": r.product_id,
            "product_name": r.product.name if r.product else None,
            "product_image": r.product.image_url if r.product else None,
            "user_id": r.user_id,
            "user_name": r.user.nickname if r.user and not r.is_anonymous else None,
            "user_avatar": r.user.avatar_url if r.user and not r.is_anonymous else None,
            "rating": r.rating,
            "content": r.content,
            "images": r.images.split(",") if r.images else [],
            "is_anonymous": r.is_anonymous,
            "is_visible": r.is_visible,
            "is_deleted": r.is_deleted,
            "like_count": r.like_count,
            "reply_count": r.reply_count,
            "created_at": r.created_at,
            "updated_at": r.updated_at,
            "follow_content": r.follow_content,
            "follow_images": r.follow_images.split(",") if r.follow_images else [],
            "follow_created_at": r.follow_created_at,
            "has_follow": r.has_follow
        } for r in reviews],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/{review_id}")
def get_admin_review(
    review_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    review = review_service.get_review_by_id(db, review_id)
    
    if not review:
        raise NotFoundException("评价不存在")
    
    return success_response(
        data={
            "id": review.id,
            "order_id": review.order_id,
            "order_no": review.order.order_no if review.order else None,
            "product_id": review.product_id,
            "product_name": review.product.name if review.product else None,
            "product_image": review.product.image_url if review.product else None,
            "user_id": review.user_id,
            "user_name": review.user.nickname if review.user and not review.is_anonymous else None,
            "user_username": review.user.username if review.user else None,
            "user_avatar": review.user.avatar_url if review.user and not review.is_anonymous else None,
            "rating": review.rating,
            "content": review.content,
            "images": review.images.split(",") if review.images else [],
            "is_anonymous": review.is_anonymous,
            "is_visible": review.is_visible,
            "is_deleted": review.is_deleted,
            "like_count": review.like_count,
            "reply_count": review.reply_count,
            "created_at": review.created_at,
            "updated_at": review.updated_at,
            "follow_content": review.follow_content,
            "follow_images": review.follow_images.split(",") if review.follow_images else [],
            "follow_created_at": review.follow_created_at,
            "has_follow": review.has_follow
        },
        message="获取评价详情成功"
    )


@router.post("/{review_id}/toggle-visible")
def toggle_review_visible(
    review_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    success, msg = review_service.toggle_visibility(db, review_id)
    
    if not success:
        raise BadRequestException(msg)
    
    review = review_service.get_review_by_id(db, review_id)
    
    return success_response(
        data={
            "id": review_id,
            "is_visible": review.is_visible if review else None
        },
        message=msg
    )


@router.delete("/{review_id}")
def delete_admin_review(
    review_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    success, msg = review_service.delete_review(db, review_id)
    
    if not success:
        raise BadRequestException(msg)
    
    return success_response(
        data={"id": review_id, "is_deleted": True},
        message=msg
    )


@router.get("/{review_id}/restore")
def restore_review(
    review_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    review = review_service.get_review_by_id(db, review_id)
    
    if not review:
        raise NotFoundException("评价不存在")
    
    review.is_deleted = False
    db.commit()
    
    return success_response(
        data={"id": review_id, "is_deleted": False},
        message="恢复成功"
    )
