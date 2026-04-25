from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os

from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.database import Base, engine, SessionLocal
from app.models import *
from app.routers import auth_router, pets_router, categories_router, products_router, upload_router, users_router, orders_router, stats_router, messages_router
from app.api.v1 import api_router as v1_router
from app.core.exceptions import AppException
from app.core.response import error_response
from app.core.logger import logger, log_info
from app.core.limiter import limiter, rate_limit_exceeded_handler
from app.middleware.logging_middleware import RequestLoggingMiddleware
from app.core.setting_manager import setting_manager
from app.services import system_setting_service


def create_tables():
    Base.metadata.create_all(bind=engine)


def ensure_upload_dir():
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)


ensure_upload_dir()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    
    db = SessionLocal()
    try:
        system_setting_service.init_default_settings(db)
        setting_manager.refresh_from_db(db)
        
        from app.models import PointsProduct
        from init_points_products import INITIAL_PRODUCTS
        existing_count = db.query(PointsProduct).count()
        
        if existing_count == 0:
            log_info("正在初始化积分商品数据...")
            for product_data in INITIAL_PRODUCTS:
                product = PointsProduct(
                    name=product_data["name"],
                    image_url=product_data["image_url"],
                    description=product_data["description"],
                    points_price=product_data["points_price"],
                    stock=product_data["stock"],
                    category=product_data["category"],
                    is_featured=product_data["is_featured"],
                    sort_order=product_data["sort_order"]
                )
                db.add(product)
            db.commit()
            log_info(f"成功初始化 {len(INITIAL_PRODUCTS)} 个积分商品")
        else:
            log_info(f"积分商品已存在 ({existing_count} 个)，跳过初始化")
            
    except Exception as e:
        log_info(f"Warning: Failed to initialize: {e}")
        db.rollback()
    finally:
        db.close()
    
    log_info(f"{settings.PROJECT_NAME} v{settings.VERSION} 启动成功")
    log_info(f"API 文档: http://localhost:8000/docs")
    yield
    log_info(f"{settings.PROJECT_NAME} 关闭")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

app.add_middleware(RequestLoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(
            message=exc.message,
            status_code=exc.status_code,
            error_code=exc.error_code
        ).model_dump()
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=error_response(
            message="服务器内部错误",
            status_code=500,
            error_code="INTERNAL_ERROR"
        ).model_dump()
    )


app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth_router, prefix=settings.API_PREFIX)
app.include_router(pets_router, prefix=settings.API_PREFIX)
app.include_router(categories_router, prefix=settings.API_PREFIX)
app.include_router(products_router, prefix=settings.API_PREFIX)
app.include_router(upload_router, prefix=settings.API_PREFIX)
app.include_router(users_router, prefix=settings.API_PREFIX)
app.include_router(orders_router, prefix=settings.API_PREFIX)
app.include_router(stats_router, prefix=settings.API_PREFIX)
app.include_router(messages_router, prefix=settings.API_PREFIX)

app.include_router(v1_router, prefix=f"{settings.API_PREFIX}/v1")


@app.get("/")
def root():
    return {
        "message": "欢迎来到 FurryHome 宠物社区 API",
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "api_versions": {
            "v1": "/api/v1"
        }
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
