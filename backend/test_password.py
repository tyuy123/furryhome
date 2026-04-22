import bcrypt

# 数据库中的密码哈希
db_hash = '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/odqKf5bD2p8JmX/2'
test_password = 'admin123'

print("=" * 60)
print("测试密码哈希有效性")
print("=" * 60)
print(f"数据库中的哈希: {db_hash}")
print(f"测试密码: {test_password}")
print()

# 1. 测试验证数据库中的哈希
print("1. 测试验证数据库中的哈希...")
try:
    result = bcrypt.checkpw(
        test_password.encode('utf-8'),
        db_hash.encode('utf-8')
    )
    print(f"   验证结果: {result}")
except Exception as e:
    print(f"   验证时抛出异常: {type(e).__name__}: {e}")

print()

# 2. 生成新的密码哈希
print("2. 生成新的密码哈希...")
try:
    salt = bcrypt.gensalt()
    new_hash = bcrypt.hashpw(test_password.encode('utf-8'), salt)
    new_hash_str = new_hash.decode('utf-8')
    print(f"   生成的哈希: {new_hash_str}")
    print(f"   盐值: {salt.decode('utf-8')}")
except Exception as e:
    print(f"   生成哈希时抛出异常: {type(e).__name__}: {e}")

print()

# 3. 验证新生成的哈希
print("3. 验证新生成的哈希...")
try:
    result = bcrypt.checkpw(
        test_password.encode('utf-8'),
        new_hash
    )
    print(f"   验证结果: {result}")
except Exception as e:
    print(f"   验证时抛出异常: {type(e).__name__}: {e}")

print()

# 4. 比较两个哈希的格式
print("4. 比较哈希格式...")
print(f"   数据库哈希长度: {len(db_hash)}")
print(f"   新生成哈希长度: {len(new_hash_str)}")
print()

# 分析 bcrypt 哈希格式
# $2b$12$xxxxxxxxxxxxxxxxxxxxxxyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy
# - $2b$: 版本标识
# - 12$: 工作因子 (cost factor)
# - 接下来22个字符: 盐值 (salt)
# - 接下来31个字符: 密码哈希

print("5. 分析哈希格式...")
print(f"   数据库哈希:")
print(f"     版本: {db_hash[0:4]}")
print(f"     工作因子: {db_hash[4:6]}")
print(f"     盐值位置: {db_hash[7:29]}")
print(f"     哈希部分: {db_hash[29:]}")
print()
print(f"   新生成哈希:")
print(f"     版本: {new_hash_str[0:4]}")
print(f"     工作因子: {new_hash_str[4:6]}")
print(f"     盐值位置: {new_hash_str[7:29]}")
print(f"     哈希部分: {new_hash_str[29:]}")

print()
print("=" * 60)
print("结论:")
print("=" * 60)

# 检查数据库哈希是否有效
try:
    # 尝试解析哈希格式
    if not db_hash.startswith('$2b$'):
        print("⚠️  警告: 数据库哈希不是有效的 bcrypt $2b$ 格式")
    else:
        print("✓ 数据库哈希格式看起来是正确的 bcrypt $2b$ 格式")
except:
    pass

print()
print("建议:")
print("1. 如果数据库哈希验证失败，需要重新生成并更新密码")
print("2. 可以使用以下 SQL 语句更新管理员密码:")
print()
print(f"   UPDATE users SET password_hash = '{new_hash_str}' WHERE username = 'admin';")
print()
