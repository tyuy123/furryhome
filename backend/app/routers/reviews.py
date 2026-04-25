from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.services.review_service import review_service
from app.core import (
    success_response,
    pagination_response,
    get_current_active_admin
)

router = APIRouter(prefix="/reviews", tags=["评价管理"], redirect_slashes=False)


@router.get("")
@router.get("/")
def get_reviews(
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
            "updated_at": r.updated_at
        } for r in reviews],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/{review_id}")
def get_review(
    review_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    review = review_service.get_review_by_id(db, review_id)
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评价不存在"
        )
    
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
            "updated_at": review.updated_at
        },
        message="获取评价详情成功"
    )


@router.post("/{review_id}/toggle-visible")
def toggle_visible(
    review_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    success, msg = review_service.toggle_visibility(db, review_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=msg
        )
    
    review = review_service.get_review_by_id(db, review_id)
    
    return success_response(
        data={
            "id": review_id,
            "is_visible": review.is_visible if review else None
        },
        message=msg
    )


@router.delete("/{review_id}")
def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    success, msg = review_service.delete_review(db, review_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=msg
        )
    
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
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评价不存在"
        )
    
    review.is_deleted = False
    db.commit()
    
    return success_response(
        data={"id": review_id, "is_deleted": False},
        message="恢复成功"
    )
