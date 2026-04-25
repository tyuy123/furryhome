from typing import Dict, Any, List, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from app.models.user import User
from app.models.pet import Pet
from app.models.product import Product
from app.models.order import Order
from app.models.video import PetVideo, VideoComment
from app.models.pet import PetComment


class StatsService:
    def get_basic_stats(self, db: Session) -> Dict[str, Any]:
        user_count = db.query(func.count(User.id)).scalar()
        pet_count = db.query(func.count(Pet.id)).scalar()
        product_count = db.query(func.count(Product.id)).scalar()
        order_count = db.query(func.count(Order.id)).scalar()
        video_count = db.query(func.count(PetVideo.id)).filter(
            PetVideo.status == "approved"
        ).scalar()
        
        return {
            "user_count": user_count or 0,
            "pet_count": pet_count or 0,
            "product_count": product_count or 0,
            "order_count": order_count or 0,
            "video_count": video_count or 0
        }

    def get_summary_stats(self, db: Session) -> Dict[str, Any]:
        user_count = db.query(func.count(User.id)).scalar()
        pet_count = db.query(func.count(Pet.id)).scalar()
        product_count = db.query(func.count(Product.id)).scalar()
        order_count = db.query(func.count(Order.id)).scalar()
        video_count = db.query(func.count(PetVideo.id)).filter(
            PetVideo.status == "approved"
        ).scalar()
        
        featured_pet_count = db.query(func.count(Pet.id)).filter(
            Pet.is_featured == 1
        ).scalar()
        
        featured_product_count = db.query(func.count(Product.id)).filter(
            Product.is_featured == 1,
            Product.is_active == 1
        ).scalar()
        
        pending_order_count = db.query(func.count(Order.id)).filter(
            Order.status == "pending"
        ).scalar()
        
        paid_order_count = db.query(func.count(Order.id)).filter(
            Order.status == "paid"
        ).scalar()
        
        total_sales = db.query(func.sum(Order.total_amount)).filter(
            Order.status == "paid"
        ).scalar()
        
        pending_video_count = db.query(func.count(PetVideo.id)).filter(
            PetVideo.status == "pending"
        ).scalar()
        
        return {
            "total_users": user_count or 0,
            "total_pets": pet_count or 0,
            "total_products": product_count or 0,
            "total_orders": order_count or 0,
            "total_videos": video_count or 0,
            "featured_pets": featured_pet_count or 0,
            "featured_products": featured_product_count or 0,
            "pending_orders": pending_order_count or 0,
            "paid_orders": paid_order_count or 0,
            "total_sales": float(total_sales) if total_sales else 0.0,
            "pending_videos": pending_video_count or 0
        }

    def get_order_status_distribution(self, db: Session) -> List[Dict[str, Any]]:
        result = db.query(
            Order.status,
            func.count(Order.id).label("count")
        ).group_by(Order.status).all()
        
        status_map = {
            "pending": "待付款",
            "paid": "已付款",
            "shipped": "已发货",
            "delivered": "已完成",
            "cancelled": "已取消"
        }
        
        return [
            {
                "name": status_map.get(r.status, r.status),
                "value": r.count or 0
            }
            for r in result
        ]

    def get_data_comparison(self, db: Session) -> List[Dict[str, Any]]:
        user_count = db.query(func.count(User.id)).scalar() or 0
        pet_count = db.query(func.count(Pet.id)).scalar() or 0
        product_count = db.query(func.count(Product.id)).scalar() or 0
        order_count = db.query(func.count(Order.id)).scalar() or 0
        video_count = db.query(func.count(PetVideo.id)).filter(
            PetVideo.status == "approved"
        ).scalar() or 0
        
        return [
            {"name": "用户", "value": user_count},
            {"name": "宠物", "value": pet_count},
            {"name": "商品", "value": product_count},
            {"name": "订单", "value": order_count},
            {"name": "视频", "value": video_count}
        ]

    def get_daily_trend(
        self,
        db: Session,
        days: int = 7
    ) -> Dict[str, Any]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        dates = []
        current = start_date
        while current <= end_date:
            dates.append(current.strftime("%Y-%m-%d"))
            current += timedelta(days=1)
        
        user_trend = self._get_daily_count(db, User, User.created_at, start_date, end_date)
        order_trend = self._get_daily_count(db, Order, Order.created_at, start_date, end_date)
        pet_trend = self._get_daily_count(db, Pet, Pet.created_at, start_date, end_date)
        video_trend = self._get_daily_count(db, PetVideo, PetVideo.created_at, start_date, end_date)
        sales_trend = self._get_daily_sales(db, start_date, end_date)
        
        users = [user_trend.get(d, 0) for d in dates]
        orders = [order_trend.get(d, 0) for d in dates]
        pets = [pet_trend.get(d, 0) for d in dates]
        videos = [video_trend.get(d, 0) for d in dates]
        sales = [sales_trend.get(d, 0.0) for d in dates]
        
        return {
            "dates": dates,
            "users": users,
            "orders": orders,
            "pets": pets,
            "videos": videos,
            "sales": sales
        }

    def _get_daily_count(
        self,
        db: Session,
        model,
        date_column,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, int]:
        result = db.query(
            func.date(date_column).label("date"),
            func.count(model.id).label("count")
        ).filter(
            date_column >= start_date,
            date_column <= end_date
        ).group_by(func.date(date_column)).all()
        
        return {str(r.date): r.count or 0 for r in result}

    def _get_daily_sales(
        self,
        db: Session,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, float]:
        result = db.query(
            func.date(Order.created_at).label("date"),
            func.sum(Order.total_amount).label("total")
        ).filter(
            Order.created_at >= start_date,
            Order.created_at <= end_date,
            Order.status == "paid"
        ).group_by(func.date(Order.created_at)).all()
        
        return {str(r.date): float(r.total) if r.total else 0.0 for r in result}

    def get_monthly_trend(
        self,
        db: Session,
        months: int = 6
    ) -> Dict[str, Any]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        
        dates = []
        current = start_date
        while current <= end_date:
            dates.append(current.strftime("%Y-%m"))
            current = (current.replace(day=28) + timedelta(days=4)).replace(day=1)
        
        user_trend = self._get_monthly_count(db, User, User.created_at, start_date, end_date)
        order_trend = self._get_monthly_count(db, Order, Order.created_at, start_date, end_date)
        sales_trend = self._get_monthly_sales(db, start_date, end_date)
        
        users = [user_trend.get(d, 0) for d in dates]
        orders = [order_trend.get(d, 0) for d in dates]
        sales = [sales_trend.get(d, 0.0) for d in dates]
        
        return {
            "dates": dates,
            "users": users,
            "orders": orders,
            "sales": sales
        }

    def _get_monthly_count(
        self,
        db: Session,
        model,
        date_column,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, int]:
        result = db.query(
            func.date_format(date_column, "%Y-%m").label("month"),
            func.count(model.id).label("count")
        ).filter(
            date_column >= start_date,
            date_column <= end_date
        ).group_by(func.date_format(date_column, "%Y-%m")).all()
        
        return {r.month: r.count or 0 for r in result}

    def _get_monthly_sales(
        self,
        db: Session,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, float]:
        result = db.query(
            func.date_format(Order.created_at, "%Y-%m").label("month"),
            func.sum(Order.total_amount).label("total")
        ).filter(
            Order.created_at >= start_date,
            Order.created_at <= end_date,
            Order.status == "paid"
        ).group_by(func.date_format(Order.created_at, "%Y-%m")).all()
        
        return {r.month: float(r.total) if r.total else 0.0 for r in result}

    def get_dashboard_stats(self, db: Session) -> Dict[str, Any]:
        basic = self.get_basic_stats(db)
        summary = self.get_summary_stats(db)
        order_distribution = self.get_order_status_distribution(db)
        data_comparison = self.get_data_comparison(db)
        daily_trend = self.get_daily_trend(db, days=7)
        monthly_trend = self.get_monthly_trend(db, months=6)
        
        return {
            "basic": basic,
            "summary": summary,
            "order_distribution": order_distribution,
            "data_comparison": data_comparison,
            "daily_trend": daily_trend,
            "monthly_trend": monthly_trend
        }


stats_service = StatsService()
