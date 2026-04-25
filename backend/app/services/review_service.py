from typing import Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_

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

    def can_follow_review(self, db: Session, user_id: int, review_id: int) -> Tuple[bool, str, Optional[ProductReview]]:
        review = db.query(ProductReview).filter(
            ProductReview.id == review_id,
            ProductReview.user_id == user_id
        ).first()
        
        if not review:
            return False, "评价不存在", None
        
        if review.has_follow:
            return False, "该评价已有追评", None
        
        if review.is_deleted:
            return False, "评价已被删除", None
        
        return True, "可以追评", review

    def create_follow_review(
        self,
        db: Session,
        user_id: int,
        review_id: int,
        content: str = "",
        images: str = ""
    ) -> Tuple[bool, str, Optional[ProductReview]]:
        can_follow, msg, review = self.can_follow_review(db, user_id, review_id)
        if not can_follow:
            return False, msg, None
        
        review.follow_content = content
        review.follow_images = images
        review.follow_created_at = datetime.utcnow()
        review.has_follow = True
        
        db.commit()
        db.refresh(review)
        
        log_info(f"[Review] 用户 {user_id} 对评价 {review_id} 追评成功")
        
        return True, "追评成功", review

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

    def get_admin_reviews(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        product_id: Optional[int] = None,
        user_name: Optional[str] = None,
        rating: Optional[int] = None,
        is_visible: Optional[bool] = None,
        is_deleted: bool = False
    ) -> Tuple[list, int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(ProductReview).options(
            joinedload(ProductReview.user),
            joinedload(ProductReview.product),
            joinedload(ProductReview.order)
        ).filter(
            ProductReview.is_deleted == is_deleted
        )
        
        if product_id is not None:
            query = query.filter(ProductReview.product_id == product_id)
        
        if user_name:
            query = query.join(User).filter(
                or_(
                    User.username.ilike(f"%{user_name}%"),
                    User.nickname.ilike(f"%{user_name}%")
                )
            )
        
        if rating is not None:
            query = query.filter(ProductReview.rating == rating)
        
        if is_visible is not None:
            query = query.filter(ProductReview.is_visible == is_visible)
        
        total = query.count()
        
        reviews = query.order_by(
            desc(ProductReview.created_at)
        ).offset(skip).limit(limit).all()
        
        return reviews, total

    def get_review_by_id(self, db: Session, review_id: int) -> Optional[ProductReview]:
        from sqlalchemy.orm import joinedload
        
        return db.query(ProductReview).options(
            joinedload(ProductReview.user),
            joinedload(ProductReview.product),
            joinedload(ProductReview.order)
        ).filter(ProductReview.id == review_id).first()

    def toggle_visibility(self, db: Session, review_id: int) -> Tuple[bool, str]:
        review = self.get_review_by_id(db, review_id)
        if not review:
            return False, "评价不存在"
        
        review.is_visible = not review.is_visible
        db.commit()
        
        log_info(f"[Review] 管理员切换评价 {review_id} 可见性: {review.is_visible}")
        
        return True, "操作成功"

    def delete_review(self, db: Session, review_id: int) -> Tuple[bool, str]:
        review = self.get_review_by_id(db, review_id)
        if not review:
            return False, "评价不存在"
        
        review.is_deleted = True
        db.commit()
        
        log_info(f"[Review] 管理员删除评价 {review_id}")
        
        return True, "删除成功"

    def reply_review(self, db: Session, review_id: int, reply: str) -> Tuple[bool, str]:
        review = self.get_review_by_id(db, review_id)
        if not review:
            return False, "评价不存在"
        
        review.reply = reply
        review.replied_at = datetime.utcnow()
        db.commit()
        
        log_info(f"[Review] 管理员回复评价 {review_id}")
        
        return True, "回复成功"


review_service = ReviewService()
