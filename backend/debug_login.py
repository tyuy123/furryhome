import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine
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
print("Debug Login Process")
print("=" * 70)
print()

# Step 1: 测试数据库连接
print("Step 1: Testing database connection...")
try:
    engine = create_engine(DATABASE_URL, echo=False)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    print("   Database connection: SUCCESS")
except Exception as e:
    print(f"   Database connection FAILED: {type(e).__name__}: {e}")
    sys.exit(1)

print()

# Step 2: 测试密码验证函数
print("Step 2: Testing password verification...")
from app.utils.security import verify_password, get_password_hash

# 测试新生成的哈希
test_password = 'admin123'
new_hash = get_password_hash(test_password)
print(f"   New generated hash for '{test_password}':")
print(f"   {new_hash}")
print(f"   Verify new hash: {verify_password(test_password, new_hash)}")

print()

# Step 3: 查询数据库中的用户
print("Step 3: Querying users from database...")
try:
    db = SessionLocal()
    
    # 查询所有用户
    from app.models.user import User
    users = db.query(User).all()
    
    print(f"   Found {len(users)} users:")
    for user in users:
        print(f"   - ID: {user.id}, Username: {user.username}, Email: {user.email}")
        print(f"     Is Admin: {user.is_admin}, Is Active: {user.is_active}")
        print(f"     Password Hash (first 50 chars): {user.password_hash[:50]}...")
        print(f"     Password Hash length: {len(user.password_hash)}")
        
        # 尝试验证密码
        expected_password = 'admin123' if user.username == 'admin' else 'password123'
        print(f"     Testing password '{expected_password}'...")
        try:
            result = verify_password(expected_password, user.password_hash)
            print(f"     Verification result: {result}")
        except Exception as e:
            print(f"     Verification ERROR: {type(e).__name__}: {e}")
        print()
    
    db.close()
    
except Exception as e:
    print(f"   Query FAILED: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print()

# Step 4: 测试创建JWT Token
print("Step 4: Testing JWT token creation...")
try:
    from app.utils.security import create_access_token
    from datetime import timedelta
    
    test_user_id = 1
    token = create_access_token(subject=test_user_id, expires_delta=timedelta(minutes=30))
    print(f"   Token created successfully:")
    print(f"   {token[:100]}...")
    print(f"   Token length: {len(token)}")
    
except Exception as e:
    print(f"   Token creation FAILED: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 70)
print("Debug Complete")
print("=" * 70)

# 提供修复建议
print()
print("If password verification failed, you need to update the password hash in database.")
print("Run these SQL commands:")
print()
print(f"-- Update admin user (admin / admin123)")
print(f"UPDATE users SET password_hash = '{new_hash}' WHERE username = 'admin';")
print()
print("-- Create hash for regular users (password123)")
regular_hash = get_password_hash('password123')
print(f"UPDATE users SET password_hash = '{regular_hash}' WHERE username IN ('user1', 'user2', 'user3');")
