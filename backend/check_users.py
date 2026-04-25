import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

# 数据库连接配置
DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
DATABASE_PORT = int(os.getenv("DATABASE_PORT", 3306))
DATABASE_USER = os.getenv("DATABASE_USER", "root")
DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "")
DATABASE_NAME = os.getenv("DATABASE_NAME", "furryhome")

# 创建数据库连接
DATABASE_URL = f"mysql+pymysql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"

print("=" * 70)
print("Check Database Users")
print("=" * 70)
print()

try:
    engine = create_engine(DATABASE_URL, echo=False)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # 查询所有用户
    from app.models.user import User
    users = db.query(User).all()
    
    print(f"Total users in database: {len(users)}")
    print()
    
    for user in users:
        print("-" * 50)
        print(f"User ID: {user.id}")
        print(f"  Username: {user.username}")
        print(f"  Email: {user.email}")
        print(f"  Nickname: {user.nickname}")
        print(f"  Is Admin: {user.is_admin}")
        print(f"  Is Active: {user.is_active}")
        print(f"  Password Hash (first 50 chars): {user.password_hash[:50]}...")
        print(f"  Password Hash length: {len(user.password_hash)}")
        print()
    
    # 检查是否有多个 admin 用户
    admin_users = db.query(User).filter(User.username == 'admin').all()
    print("=" * 70)
    print(f"Users with username 'admin': {len(admin_users)}")
    for user in admin_users:
        print(f"  ID: {user.id}, Email: {user.email}, Is Admin: {user.is_admin}")
    
    print()
    print("=" * 70)
    print("Analysis and Recommendations")
    print("=" * 70)
    print()
    
    # 检查初始化脚本中的 admin 用户 (ID=1, email=admin@furryhome.com)
    expected_admin = db.query(User).filter(User.email == 'admin@furryhome.com').first()
    if expected_admin:
        print(f"Expected admin user found (ID={expected_admin.id}):")
        print(f"  Username: {expected_admin.username}")
        print(f"  Email: {expected_admin.email}")
        print(f"  Is Admin: {expected_admin.is_admin}")
        if expected_admin.is_admin:
            print("  Status: This is the CORRECT admin user")
        else:
            print("  Status: ERROR - is_admin should be True!")
            print()
            print("  SQL to fix:")
            print(f"  UPDATE users SET is_admin = 1 WHERE id = {expected_admin.id};")
    else:
        print("Expected admin user NOT FOUND (email=admin@furryhome.com)")
    
    print()
    
    # 检查当前登录的 admin 用户 (可能是另一个)
    other_admin = db.query(User).filter(User.username == 'admin', User.email != 'admin@furryhome.com').first()
    if other_admin:
        print(f"Other 'admin' user found (ID={other_admin.id}):")
        print(f"  Username: {other_admin.username}")
        print(f"  Email: {other_admin.email}")
        print(f"  Is Admin: {other_admin.is_admin}")
        if other_admin.is_admin:
            print("  Status: This user also has admin privileges")
        else:
            print("  Status: This user is NOT an admin!")
            print()
            print("  This is likely the user you're logging in with.")
            print("  To fix this, you can either:")
            print(f"  1. Make this user admin: UPDATE users SET is_admin = 1 WHERE id = {other_admin.id};")
            print(f"  2. Or use the correct admin user (if exists) with email admin@furryhome.com")
    
    db.close()
    
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 70)
print("Quick Fix SQL Commands")
print("=" * 70)
print()
print("To make user with username 'admin' an administrator:")
print("  UPDATE users SET is_admin = 1 WHERE username = 'admin';")
print()
print("Or to update a specific user by ID:")
print("  UPDATE users SET is_admin = 1 WHERE id = [user_id];")
print()
