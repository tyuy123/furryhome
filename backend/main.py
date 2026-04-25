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
from app.routers import auth_router, pets_router, categories_router, products_router, upload_router, users_router, orders_router, stats_router, messages_router, reviews_router
from app.api.v1 import api_router as v1_router
from app.core.exceptions import AppException
from app.core.response import error_response
from app.core.logger import logger, log_info
from app.core.limiter import limiter, rate_limit_exceeded_handler
from app.middleware.logging_middleware import RequestLoggingMiddleware
from app.core.setting_manager import setting_manager
from app.services import system_setting_service


INITIAL_PRODUCTS = [
    {
        "name": "可爱宠物项圈",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20pet%20collar%20with%20bow&image_size=square",
        "description": "舒适柔软的宠物项圈，适合猫咪和小型犬，多种颜色可选",
        "points_price": 500,
        "stock": 100,
        "category": "accessories",
        "is_featured": True,
        "sort_order": 1
    },
    {
        "name": "宠物零食礼包",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=assorted%20pet%20treats%20and%20snacks&image_size=square",
        "description": "精选宠物零食大礼包，包含多种口味，健康美味",
        "points_price": 300,
        "stock": 200,
        "category": "food",
        "is_featured": True,
        "sort_order": 2
    },
    {
        "name": "宠物玩具套装",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20toys%20collection&image_size=square",
        "description": "五件套宠物玩具，耐咬材质，让宠物快乐玩耍",
        "points_price": 400,
        "stock": 150,
        "category": "toys",
        "is_featured": True,
        "sort_order": 3
    },
    {
        "name": "宠物沐浴露",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=pet%20shampoo%20bottle%20with%20flowers&image_size=square",
        "description": "天然植物配方宠物沐浴露，温和清洁，留香持久",
        "points_price": 250,
        "stock": 100,
        "category": "grooming",
        "is_featured": False,
        "sort_order": 4
    },
    {
        "name": "宠物窝垫",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cozy%20pet%20bed%20and%20cushion&image_size=square",
        "description": "柔软舒适宠物窝垫，可拆洗设计，四季通用",
        "points_price": 800,
        "stock": 50,
        "category": "furniture",
        "is_featured": True,
        "sort_order": 5
    },
    {
        "name": "宠物指甲剪",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=pet%20nail%20clipper%20and%20grooming%20tools&image_size=square",
        "description": "专业宠物指甲剪，安全防剪血线，新手也能轻松使用",
        "points_price": 200,
        "stock": 200,
        "category": "grooming",
        "is_featured": False,
        "sort_order": 6
    },
    {
        "name": "宠物牵引绳",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20leash%20and%20harness&image_size=square",
        "description": "可调节长度宠物牵引绳，反光设计，夜间遛弯更安全",
        "points_price": 350,
        "stock": 100,
        "category": "accessories",
        "is_featured": False,
        "sort_order": 7
    },
    {
        "name": "宠物自动喂食器",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=automatic%20pet%20feeder%20smart%20device&image_size=square",
        "description": "智能自动喂食器，定时定量喂食，出差旅行无忧",
        "points_price": 1500,
        "stock": 30,
        "category": "furniture",
        "is_featured": True,
        "sort_order": 8
    },
    {
        "name": "宠物梳毛器",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=pet%20grooming%20brush%20and%20comb&image_size=square",
        "description": "一键除毛宠物梳毛器，轻松去除浮毛，减少掉毛烦恼",
        "points_price": 180,
        "stock": 150,
        "category": "grooming",
        "is_featured": False,
        "sort_order": 9
    },
    {
        "name": "宠物益生菌",
        "image_url": "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=pet%20probiotic%20supplement%20bottle&image_size=square",
        "description": "宠物专用益生菌，调理肠胃，改善消化，增强免疫力",
        "points_price": 280,
        "stock": 100,
        "category": "food",
        "is_featured": False,
        "sort_order": 10
    }
]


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
app.include_router(reviews_router, prefix=settings.API_PREFIX)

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
