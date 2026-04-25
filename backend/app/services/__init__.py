from app.services.auth_service import auth_service
from app.services.user_service import user_service
from app.services.pet_service import pet_service
from app.services.product_service import product_service
from app.services.order_service import order_service
from app.services.category_service import category_service
from app.services.stats_service import stats_service
from app.services.system_setting_service import system_setting_service
from app.services.video_service import video_service
from app.services.message_service import message_service
from app.services.captcha_service import captcha_service
from app.services.points_service import points_service
from app.services.review_service import review_service

__all__ = [
    "auth_service",
    "user_service",
    "pet_service",
    "product_service",
    "order_service",
    "category_service",
    "stats_service",
    "system_setting_service",
    "video_service",
    "message_service",
    "captcha_service",
    "points_service",
    "review_service"
]
