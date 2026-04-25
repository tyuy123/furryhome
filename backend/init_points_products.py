import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import PointsProduct
from app.core.logger import log_info, log_warning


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


def init_points_products():
    db = SessionLocal()
    try:
        existing_count = db.query(PointsProduct).count()
        
        if existing_count > 0:
            log_info(f"积分商品已存在 ({existing_count} 个)，跳过初始化")
            return
        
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
        
    except Exception as e:
        log_warning(f"初始化积分商品失败: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_points_products()
