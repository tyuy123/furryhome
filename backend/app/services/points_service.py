from datetime import datetime, date
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import User, CheckInRecord, PointsRecord, PointsProduct, PointsOrder
from app.core.logger import log_info, log_debug, log_warning


class PointsService:
    CHECK_IN_POINTS = 100

    def get_today_check_in(self, db: Session, user_id: int) -> Optional[CheckInRecord]:
        today = date.today()
        return db.query(CheckInRecord).filter(
            CheckInRecord.user_id == user_id,
            CheckInRecord.check_in_date == today
        ).first()

    def get_streak_days(self, db: Session, user_id: int) -> int:
        today = date.today()
        yesterday = date.fromordinal(today.toordinal() - 1)
        
        latest_record = db.query(CheckInRecord).filter(
            CheckInRecord.user_id == user_id
        ).order_by(CheckInRecord.check_in_date.desc()).first()
        
        if not latest_record:
            return 0
        
        if latest_record.check_in_date == today:
            return latest_record.streak_days
        elif latest_record.check_in_date == yesterday:
            return latest_record.streak_days
        else:
            return 0

    def get_check_in_status(self, db: Session, user_id: int) -> dict:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {
                "today_checked": False,
                "current_points": 0,
                "total_points": 0,
                "streak_days": 0,
                "last_check_in": None
            }
        
        today_checked = self.get_today_check_in(db, user_id) is not None
        streak_days = self.get_streak_days(db, user_id)
        
        latest_record = db.query(CheckInRecord).filter(
            CheckInRecord.user_id == user_id
        ).order_by(CheckInRecord.check_in_date.desc()).first()
        
        return {
            "today_checked": today_checked,
            "current_points": user.points or 0,
            "total_points": user.total_points or 0,
            "streak_days": streak_days,
            "last_check_in": latest_record.check_in_date if latest_record else None
        }

    def check_in(self, db: Session, user_id: int) -> Tuple[bool, str, Optional[CheckInRecord]]:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False, "用户不存在", None
        
        if self.get_today_check_in(db, user_id):
            return False, "今日已签到", None
        
        today = date.today()
        yesterday = date.fromordinal(today.toordinal() - 1)
        
        latest_record = db.query(CheckInRecord).filter(
            CheckInRecord.user_id == user_id
        ).order_by(CheckInRecord.check_in_date.desc()).first()
        
        if latest_record and latest_record.check_in_date == yesterday:
            streak_days = latest_record.streak_days + 1
        else:
            streak_days = 1
        
        balance_before = user.points or 0
        balance_after = balance_before + self.CHECK_IN_POINTS
        
        check_in_record = CheckInRecord(
            user_id=user_id,
            check_in_date=today,
            points_earned=self.CHECK_IN_POINTS,
            streak_days=streak_days
        )
        db.add(check_in_record)
        
        user.points = balance_after
        user.total_points = (user.total_points or 0) + self.CHECK_IN_POINTS
        
        points_record = PointsRecord(
            user_id=user_id,
            points=self.CHECK_IN_POINTS,
            balance_before=balance_before,
            balance_after=balance_after,
            type="check_in",
            description=f"签到获得 {self.CHECK_IN_POINTS} 积分（连续签到 {streak_days} 天）"
        )
        db.add(points_record)
        
        db.commit()
        db.refresh(check_in_record)
        db.refresh(user)
        
        log_info(f"[CheckIn] 用户 {user_id} 签到成功，获得 {self.CHECK_IN_POINTS} 积分，当前积分: {balance_after}")
        
        return True, f"签到成功！获得 {self.CHECK_IN_POINTS} 积分", check_in_record

    def get_points_records(self, db: Session, user_id: int, page: int = 1, page_size: int = 20) -> Tuple[list, int]:
        query = db.query(PointsRecord).filter(PointsRecord.user_id == user_id)
        
        total = query.count()
        
        records = query.order_by(PointsRecord.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return records, total

    def add_points(self, db: Session, user_id: int, points: int, record_type: str, description: str = "") -> bool:
        if points <= 0:
            return False
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        balance_before = user.points or 0
        balance_after = balance_before + points
        
        user.points = balance_after
        user.total_points = (user.total_points or 0) + points
        
        points_record = PointsRecord(
            user_id=user_id,
            points=points,
            balance_before=balance_before,
            balance_after=balance_after,
            type=record_type,
            description=description
        )
        db.add(points_record)
        
        db.commit()
        log_info(f"[Points] 用户 {user_id} 增加 {points} 积分，当前积分: {balance_after}")
        
        return True

    def spend_points(self, db: Session, user_id: int, points: int, record_type: str, description: str = "") -> Tuple[bool, str]:
        if points <= 0:
            return False, "积分数量必须大于0"
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False, "用户不存在"
        
        balance_before = user.points or 0
        if balance_before < points:
            return False, "积分不足"
        
        balance_after = balance_before - points
        
        user.points = balance_after
        
        points_record = PointsRecord(
            user_id=user_id,
            points=-points,
            balance_before=balance_before,
            balance_after=balance_after,
            type=record_type,
            description=description
        )
        db.add(points_record)
        
        db.commit()
        log_info(f"[Points] 用户 {user_id} 消费 {points} 积分，当前积分: {balance_after}")
        
        return True, "积分消费成功"

    def get_products(self, db: Session, category: Optional[str] = None, page: int = 1, page_size: int = 20) -> Tuple[list, int]:
        query = db.query(PointsProduct).filter(PointsProduct.is_active == True)
        
        if category:
            query = query.filter(PointsProduct.category == category)
        
        total = query.count()
        
        products = query.order_by(
            PointsProduct.sort_order.asc(),
            PointsProduct.created_at.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()
        
        return products, total

    def get_product(self, db: Session, product_id: int) -> Optional[PointsProduct]:
        return db.query(PointsProduct).filter(
            PointsProduct.id == product_id,
            PointsProduct.is_active == True
        ).first()

    def exchange_product(self, db: Session, user_id: int, product_id: int, quantity: int = 1, 
                         contact_name: Optional[str] = None, contact_phone: Optional[str] = None,
                         address: Optional[str] = None, remark: Optional[str] = None) -> Tuple[bool, str, Optional[PointsOrder]]:
        if quantity <= 0:
            return False, "兑换数量必须大于0", None
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False, "用户不存在", None
        
        product = self.get_product(db, product_id)
        if not product:
            return False, "商品不存在或已下架", None
        
        if product.stock < quantity:
            return False, "库存不足", None
        
        total_points = product.points_price * quantity
        
        if (user.points or 0) < total_points:
            return False, f"积分不足，需要 {total_points} 积分", None
        
        balance_before = user.points or 0
        balance_after = balance_before - total_points
        
        user.points = balance_after
        product.stock -= quantity
        product.sales_count += quantity
        
        order_no = f"PO{datetime.now().strftime('%Y%m%d%H%M%S')}{user_id:06d}"
        
        order = PointsOrder(
            order_no=order_no,
            user_id=user_id,
            product_id=product_id,
            points_spent=total_points,
            quantity=quantity,
            status="pending",
            contact_name=contact_name,
            contact_phone=contact_phone,
            address=address,
            remark=remark
        )
        db.add(order)
        
        points_record = PointsRecord(
            user_id=user_id,
            points=-total_points,
            balance_before=balance_before,
            balance_after=balance_after,
            type="exchange",
            description=f"兑换商品: {product.name} x{quantity}，消费 {total_points} 积分",
            source_id=product_id,
            source_type="points_product"
        )
        db.add(points_record)
        
        db.commit()
        db.refresh(order)
        
        log_info(f"[Exchange] 用户 {user_id} 成功兑换商品 {product_id} x{quantity}，消费 {total_points} 积分")
        
        return True, "兑换成功", order

    def get_user_orders(self, db: Session, user_id: int, page: int = 1, page_size: int = 20) -> Tuple[list, int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(PointsOrder).options(
            joinedload(PointsOrder.product)
        ).filter(PointsOrder.user_id == user_id)
        
        total = query.count()
        
        orders = query.order_by(PointsOrder.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return orders, total


points_service = PointsService()
