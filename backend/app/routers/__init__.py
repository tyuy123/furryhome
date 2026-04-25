from app.routers.auth import router as auth_router
from app.routers.pets import router as pets_router
from app.routers.categories import router as categories_router
from app.routers.products import router as products_router
from app.routers.upload import router as upload_router
from app.routers.users import router as users_router
from app.routers.orders import router as orders_router
from app.routers.stats import router as stats_router
from app.routers.messages import router as messages_router
from app.routers.reviews import router as reviews_router

__all__ = ["auth_router", "pets_router", "categories_router", "products_router", "upload_router", "users_router", "orders_router", "stats_router", "messages_router", "reviews_router"]
