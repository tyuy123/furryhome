from fastapi import APIRouter
from app.api.v1.auth import router as auth_router, router_users as users_router
from app.api.v1.pets import router as pets_router
from app.api.v1.products import router as products_router, router_categories as categories_router
from app.api.v1.orders import router as orders_router
from app.api.v1.stats import router as stats_router
from app.api.v1.upload import router as upload_router
from app.api.v1.search import router as search_router
from app.api.v1.settings import router as settings_router
from app.api.v1.videos import router as videos_router
from app.api.v1.virtual_pet import router as virtual_pet_router
from app.api.v1.messages import router as messages_router
from app.api.v1.captcha import router as captcha_router
from app.api.v1.points import router as points_router
from app.api.v1.reviews import router as reviews_router
from app.api.v1.support import router as support_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(pets_router)
api_router.include_router(products_router)
api_router.include_router(categories_router)
api_router.include_router(orders_router)
api_router.include_router(stats_router)
api_router.include_router(upload_router)
api_router.include_router(search_router)
api_router.include_router(settings_router)
api_router.include_router(videos_router)
api_router.include_router(virtual_pet_router)
api_router.include_router(messages_router)
api_router.include_router(captcha_router)
api_router.include_router(points_router)
api_router.include_router(reviews_router)
api_router.include_router(support_router)

__all__ = ["api_router"]
