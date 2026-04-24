import bcrypt

def generate_password_hash(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except (ValueError, Exception):
        return False

print("=" * 60)
print("生成有效的 bcrypt 密码哈希")
print("=" * 60)
print()

# 管理员密码: admin123
admin_password = 'admin123'
admin_hash = generate_password_hash(admin_password)
print(f"管理员密码: {admin_password}")
print(f"生成的哈希: {admin_hash}")
print(f"验证结果: {verify_password(admin_password, admin_hash)}")
print()

# 普通用户密码: password123
user_password = 'password123'
user_hash = generate_password_hash(user_password)
print(f"普通用户密码: {user_password}")
print(f"生成的哈希: {user_hash}")
print(f"验证结果: {verify_password(user_password, user_hash)}")
print()

print("=" * 60)
print("SQL 更新语句")
print("=" * 60)
print()
print("-- 更新管理员密码 (admin / admin123)")
print(f"UPDATE users SET password_hash = '{admin_hash}' WHERE username = 'admin';")
print()
print("-- 更新所有普通用户密码 (user1/user2/user3 / password123)")
print(f"UPDATE users SET password_hash = '{user_hash}' WHERE username IN ('user1', 'user2', 'user3');")
print()
print("=" * 60)
print("完整的初始化 SQL（用于新数据库）")
print("=" * 60)
print()

print(f"""
-- 插入管理员用户（密码：admin123）
INSERT INTO users (username, email, password_hash, nickname, is_admin) VALUES
(
    'admin', 
    'admin@furryhome.com', 
    '{admin_hash}',
    '管理员',
    1
);

-- 插入普通用户（密码：password123）
INSERT INTO users (username, email, password_hash, nickname, avatar_url, bio) VALUES
(
    'user1', 
    'user1@example.com', 
    '{user_hash}',
    '花花',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20cat%20avatar%20icon&image_size=square',
    '喜欢小动物的铲屎官'
),
(
    'user2', 
    'user2@example.com', 
    '{user_hash}',
    'Lily',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20dog%20avatar%20icon&image_size=square',
    '热爱分享宠物日常'
),
(
    'user3', 
    'user3@example.com', 
    '{user_hash}',
    '小仓鼠',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20hamster%20avatar%20icon&image_size=square',
    '养了三只小仓鼠'
);
""")
