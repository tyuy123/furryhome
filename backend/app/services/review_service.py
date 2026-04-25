from typing import Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.models import ProductReview, Order, User, Product
from app.core.logger import log_info, log_debug


class ReviewService:
    def get_user_pending_reviews(self, db: Session, user_id: int, page: int = 1, page_size: int = 20) -> Tuple[list, int]:
        query = db.query(Order).filter(
            Order.user_id == user_id,
            Order.status == "completed",
            Order.is_reviewed == False
        )
        
        total = query.count()
        
        orders = query.order_by(
            desc(Order.completed_at)
        ).offset((page - 1) * page_size).limit(page_size).all()
        
        return orders, total

    def get_product_reviews(self, db: Session, product_id: int, page: int = 1, page_size: int = 20) -> Tuple[list, int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(ProductReview).options(
            joinedload(ProductReview.user)
        ).filter(
            ProductReview.product_id == product_id,
            ProductReview.is_visible == True,
            ProductReview.is_deleted == False
        )
        
        total = query.count()
        
        reviews = query.order_by(
            desc(ProductReview.created_at)
        ).offset((page - 1) * page_size).limit(page_size).all()
        
        return reviews, total

    def get_product_rating_stats(self, db: Session, product_id: int) -> dict:
        reviews = db.query(ProductReview).filter(
            ProductReview.product_id == product_id,
            ProductReview.is_visible == True,
            ProductReview.is_deleted == False
        ).all()
        
        total_count = len(reviews)
        if total_count == 0:
            return {
                "average_rating": 0,
                "total_count": 0,
                "rating_distribution": {
                    "5": 0, "4": 0, "3": 0, "2": 0, "1": 0
                }
            }
        
        total_rating = sum(r.rating for r in reviews)
        average_rating = round(total_rating / total_count, 1)
        
        distribution = {"5": 0, "4": 0, "3": 0, "2": 0, "1": 0}
        for r in reviews:
            distribution[str(r.rating)] = distribution.get(str(r.rating), 0) + 1
        
        return {
            "average_rating": average_rating,
            "total_count": total_count,
            "rating_distribution": distribution
        }

    def can_review_order(self, db: Session, user_id: int, order_id: int) -> Tuple[bool, str]:
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()
        
        if not order:
            return False, "订单不存在"
        
        if order.status != "completed":
            return False, "只能对已完成的订单进行评价"
        
        if order.is_reviewed:
            return False, "该订单已评价过"
        
        existing_review = db.query(ProductReview).filter(
            ProductReview.order_id == order_id,
            ProductReview.user_id == user_id
        ).first()
        
        if existing_review:
            return False, "该订单已评价过"
        
        return True, "可以评价"

    def create_review(self, db: Session, user_id: int, order_id: int, 
                      rating: int, content: str = "", images: str = "", 
                      is_anonymous: bool = False) -> Tuple[bool, str, Optional[ProductReview]]:
        if rating < 1 or rating > 5:
            return False, "评分必须在 1-5 星之间", None
        
        can_review, msg = self.can_review_order(db, user_id, order_id)
        if not can_review:
            return False, msg, None
        
        order = db.query(Order).filter(Order.id == order_id).first()
        
        review = ProductReview(
            order_id=order_id,
            product_id=order.product_id,
            user_id=user_id,
            rating=rating,
            content=content,
            images=images,
            is_anonymous=is_anonymous
        )
        db.add(review)
        
        order.is_reviewed = True
        
        db.commit()
        db.refresh(review)
        
        log_info(f"[Review] 用户 {user_id} 对订单 {order_id} 评价成功，评分: {rating}")
        
        return True, "评价成功", review

    def get_review_by_order_id(self, db: Session, order_id: int, user_id: int) -> Optional[ProductReview]:
        return db.query(ProductReview).filter(
            ProductReview.order_id == order_id,
            ProductReview.user_id == user_id
        ).first()

    def get_user_reviews(self, db: Session, user_id: int, page: int = 1, page_size: int = 20) -> Tuple[list, int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(ProductReview).options(
            joinedload(ProductReview.product)
        ).filter(
            ProductReview.user_id == user_id,
            ProductReview.is_deleted == False
        )
        
        total = query.count()
        
        reviews = query.order_by(
            desc(ProductReview.created_at)
        ).offset((page - 1) * page_size).limit(page_size).all()
        
        return reviews, total


review_service = ReviewService()
