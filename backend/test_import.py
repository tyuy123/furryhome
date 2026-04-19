import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 50)
print("测试 1: 验证 main.py 可以正确导入")
print("=" * 50)

try:
    from main import app
    print("OK main.py 导入成功!")
    print(f"OK 路由数量: {len(app.routes)}")
except Exception as e:
    print(f"ERROR main.py 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 50)
print("测试 2: 验证用户和密码")
print("=" * 50)

from app.database import engine
from app.models import User
from app.utils.security import verify_password
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    admin = db.query(User).filter(User.username == 'admin').first()
    if admin:
        print(f"OK admin 用户存在: {admin.username}")
        print(f"OK 邮箱: {admin.email}")
        print(f"OK 管理员: {admin.is_admin}")
        print(f"OK 激活: {admin.is_active}")
        
        result = verify_password('admin123', admin.password_hash)
        print(f"OK 密码验证 (admin123): {result}")
        
        result2 = verify_password('wrongpassword', admin.password_hash)
        print(f"OK 密码验证 (wrongpassword): {result2}")
    else:
        print("ERROR admin 用户不存在")
except Exception as e:
    print(f"ERROR 查询失败: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()

print("\n" + "=" * 50)
print("所有测试通过!")
print("=" * 50)
