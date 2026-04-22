import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine
from app.models import Category
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    categories = db.query(Category).all()
    print(f"分类数量: {len(categories)}")
    
    for cat in categories:
        print(f"  ID: {cat.id}, 名称: {cat.name}, 描述: {cat.description}")
    
    if len(categories) == 0:
        print("\n数据库中没有分类数据，正在插入...")
        default_categories = [
            ("狗粮", "各类狗粮产品"),
            ("猫粮", "各类猫粮产品"),
            ("猫抓板", "猫抓板类用品"),
            ("猫砂", "猫砂类产品"),
            ("狗窝", "狗狗窝类产品"),
            ("猫窝", "猫咪窝类产品"),
            ("化毛膏", "猫咪化毛膏产品"),
        ]
        
        for name, desc in default_categories:
            existing = db.query(Category).filter(Category.name == name).first()
            if not existing:
                new_cat = Category(name=name, description=desc)
                db.add(new_cat)
                print(f"  已添加: {name}")
        
        db.commit()
        print("\n分类数据插入完成!")
        
        categories = db.query(Category).all()
        print(f"现在分类数量: {len(categories)}")
        for cat in categories:
            print(f"  ID: {cat.id}, 名称: {cat.name}")
            
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
