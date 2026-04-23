import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine
from app.models import Category
from app.schemas import CategoryResponse
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    categories = db.query(Category).all()
    print(f"分类数量: {len(categories)}")
    
    for cat in categories:
        print(f"\n原始数据:")
        print(f"  id: {cat.id}")
        print(f"  name: {cat.name}")
        print(f"  description: {cat.description}")
        print(f"  created_at: {cat.created_at}")
        print(f"  updated_at: {cat.updated_at}")
        print(f"  created_at type: {type(cat.created_at)}")
        
        print("\n尝试转换为 Pydantic 模型:")
        try:
            response = CategoryResponse.model_validate(cat)
            print(f"  成功: {response.model_dump()}")
        except Exception as e:
            print(f"  失败: {e}")
            import traceback
            traceback.print_exc()
            
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
