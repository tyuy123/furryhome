-- ============================================
-- FurryHome 数据库密码修复脚本
-- 问题：原初始化脚本中的密码哈希是无效的 bcrypt 哈希
-- 修复：使用真正的 bcrypt 哈希替换
-- ============================================

USE furryhome;

-- 更新管理员密码 (用户名: admin, 密码: admin123)
UPDATE users 
SET password_hash = '$2b$12$qmxHkX.EWPCwX3ybQRrAcOtfTpTLrCrO9f9hI3zTQ5HOAgqsHWDae' 
WHERE username = 'admin';

-- 更新所有普通用户密码 (用户名: user1/user2/user3, 密码: password123)
UPDATE users 
SET password_hash = '$2b$12$NOXW9DOaE8uAF0kavTYh8eWNaxBsVrvLVw3J86KE3ER3pXTnKE1Oq' 
WHERE username IN ('user1', 'user2', 'user3');

-- 验证更新结果
SELECT 
    id, 
    username, 
    email, 
    nickname, 
    is_admin, 
    is_active,
    CASE 
        WHEN username = 'admin' THEN 'admin123'
        ELSE 'password123'
    END AS expected_password
FROM users;

-- ============================================
-- 使用说明
-- ============================================
/*
1. 方法一：在 MySQL 命令行中执行此脚本：
   mysql -u root -p < fix_passwords.sql

2. 方法二：登录 MySQL 后执行：
   source d:/qianshi/furryhome/backend/database/fix_passwords.sql

3. 或者手动执行 UPDATE 语句：
   先登录 MySQL，选择数据库：
   USE furryhome;
   
   然后执行：
   UPDATE users SET password_hash = '$2b$12$qmxHkX.EWPCwX3ybQRrAcOtfTpTLrCrO9f9hI3zTQ5HOAgqsHWDae' WHERE username = 'admin';
   UPDATE users SET password_hash = '$2b$12$NOXW9DOaE8uAF0kavTYh8eWNaxBsVrvLVw3J86KE3ER3pXTnKE1Oq' WHERE username IN ('user1', 'user2', 'user3');

4. 登录测试：
   - 管理员: 用户名 admin, 密码 admin123
   - 普通用户: 用户名 user1/user2/user3, 密码 password123
*/
