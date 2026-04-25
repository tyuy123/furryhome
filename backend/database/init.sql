-- ============================================
-- FurryHome 宠物社区数据库初始化脚本
-- ============================================

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS furryhome 
DEFAULT CHARACTER SET utf8mb4 
DEFAULT COLLATE utf8mb4_unicode_ci;

USE furryhome;

-- ============================================
-- 1. 用户表 (users)
-- ============================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nickname VARCHAR(50),
    avatar_url TEXT,
    bio TEXT,
    is_active TINYINT(1) DEFAULT 1,
    is_admin TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 2. 宠物表 (pets)
-- ============================================
CREATE TABLE IF NOT EXISTS pets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    image_url TEXT NOT NULL,
    description TEXT,
    owner_id INT NOT NULL,
    likes_count INT DEFAULT 0,
    comments_count INT DEFAULT 0,
    is_featured TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_owner_id (owner_id),
    INDEX idx_is_featured (is_featured),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 3. 宠物点赞表 (pet_likes)
-- ============================================
CREATE TABLE IF NOT EXISTS pet_likes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    user_id INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_pet_id (pet_id),
    INDEX idx_user_id (user_id),
    UNIQUE KEY uk_pet_user (pet_id, user_id),
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 4. 宠物评论表 (pet_comments)
-- ============================================
CREATE TABLE IF NOT EXISTS pet_comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    user_id INT NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_pet_id (pet_id),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 5. 订单表 (orders)
-- ============================================
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    product_name VARCHAR(200) NOT NULL,
    product_image TEXT,
    product_price DECIMAL(10, 2) NOT NULL,
    quantity INT DEFAULT 1,
    total_amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    receiver_name VARCHAR(50),
    receiver_phone VARCHAR(20),
    receiver_address TEXT,
    paid_at DATETIME,
    shipped_at DATETIME,
    completed_at DATETIME,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_order_no (order_no),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 6. 分类表 (categories)
-- ============================================
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description VARCHAR(200),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 7. 商品表 (products)
-- ============================================
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    image_url TEXT NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    original_price DECIMAL(10, 2),
    stock INT DEFAULT 0,
    category VARCHAR(50),
    is_featured TINYINT(1) DEFAULT 0,
    is_active TINYINT(1) DEFAULT 1,
    sales_count INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_is_featured (is_featured),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 插入初始数据
-- ============================================

-- 插入分类数据
INSERT INTO categories (name, description) VALUES
('狗粮', '各类狗粮产品'),
('猫粮', '各类猫粮产品'),
('猫抓板', '猫抓板类用品'),
('猫砂', '猫砂类产品'),
('狗窝', '狗狗窝类产品'),
('猫窝', '猫咪窝类产品'),
('化毛膏', '猫咪化毛膏产品');

-- 插入管理员用户（密码：admin123）
-- 注意：密码已使用 bcrypt 加密，对应的明文是 'admin123'
INSERT INTO users (username, email, password_hash, nickname, is_admin) VALUES
(
    'admin', 
    'admin@furryhome.com', 
    '$2b$12$qmxHkX.EWPCwX3ybQRrAcOtfTpTLrCrO9f9hI3zTQ5HOAgqsHWDae',
    '管理员',
    1
);

-- 插入普通用户（密码：password123）
INSERT INTO users (username, email, password_hash, nickname, avatar_url, bio) VALUES
(
    'user1', 
    'user1@example.com', 
    '$2b$12$NOXW9DOaE8uAF0kavTYh8eWNaxBsVrvLVw3J86KE3ER3pXTnKE1Oq',
    '花花',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20cat%20avatar%20icon&image_size=square',
    '喜欢小动物的铲屎官'
),
(
    'user2', 
    'user2@example.com', 
    '$2b$12$NOXW9DOaE8uAF0kavTYh8eWNaxBsVrvLVw3J86KE3ER3pXTnKE1Oq',
    'Lily',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20dog%20avatar%20icon&image_size=square',
    '热爱分享宠物日常'
),
(
    'user3', 
    'user3@example.com', 
    '$2b$12$NOXW9DOaE8uAF0kavTYh8eWNaxBsVrvLVw3J86KE3ER3pXTnKE1Oq',
    '小仓鼠',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20hamster%20avatar%20icon&image_size=square',
    '养了三只小仓鼠'
);

-- 插入精选宠物数据
INSERT INTO pets (name, image_url, description, owner_id, likes_count, comments_count, is_featured) VALUES
(
    'Buddy',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20sleeping%20cat%20close%20up%20photo&image_size=square',
    '今天睡了18个小时，真是一只懒猫！',
    2,
    120,
    35,
    1
),
(
    'Lily',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20happy%20golden%20retriever%20dog%20running%20in%20grass&image_size=square',
    '今天在公园跑得超级开心！',
    3,
    35,
    10,
    1
),
(
    'Hamster',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20hamster%20holding%20food%20close%20up&image_size=square',
    '终于吃到了最爱的瓜子！',
    4,
    25,
    1,
    1
),
(
    'Rabbit',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20rabbit%20sitting%20in%20grass&image_size=square',
    '今天天气真好，出来晒晒太阳',
    4,
    35,
    1,
    1
);

-- 插入商品数据
INSERT INTO products (name, image_url, description, price, original_price, stock, category, is_featured, is_active) VALUES
(
    '舒适猫窝',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cozy%20soft%20cat%20bed%20round%20shape&image_size=square',
    '柔软舒适的猫窝，让猫咪有个温暖的家。采用高品质材料，透气性好，四季通用。',
    45.00,
    59.00,
    100,
    '猫用品',
    1,
    1
),
(
    '营养狗粮',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=premium%20dog%20food%20bag%20with%20dog%20image&image_size=square',
    '全面均衡营养配方，适合各个年龄段的狗狗。添加益生菌，呵护肠胃健康。',
    29.99,
    39.99,
    200,
    '狗粮',
    1,
    1
),
(
    '互动玩具',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20toys%20balls%20and%20chew%20toys&image_size=square',
    '耐咬耐磨，适合各种大小的宠物。发声设计，增加宠物玩耍兴趣。',
    18.50,
    25.00,
    150,
    '玩具',
    1,
    1
),
(
    '猫咪零食',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cat%20treats%20snacks%20in%20packaging&image_size=square',
    '新鲜三文鱼配方，高蛋白低脂肪，是训练奖励的好选择。',
    15.80,
    NULL,
    300,
    '零食',
    0,
    1
),
(
    '宠物牵引绳',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20leash%20and%20collar&image_size=square',
    '反光设计，夜间出行更安全。可调节长度，适合各种体型的狗狗。',
    25.00,
    35.00,
    80,
    '狗用品',
    0,
    1
);

-- 插入订单测试数据
INSERT INTO orders (
    order_no, user_id, product_id, product_name, product_image, 
    product_price, quantity, total_amount, status, 
    receiver_name, receiver_phone, receiver_address
) VALUES
(
    'FH202403200001',
    2,
    1,
    '舒适猫窝',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cozy%20soft%20cat%20bed%20round%20shape&image_size=square',
    45.00,
    2,
    90.00,
    'paid',
    '花花',
    '138****8888',
    '北京市朝阳区xxx街道xxx号'
),
(
    'FH202403190002',
    3,
    2,
    '营养狗粮',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=premium%20dog%20food%20bag%20with%20dog%20image&image_size=square',
    29.99,
    3,
    89.97,
    'shipped',
    'Lily',
    '139****6666',
    '上海市浦东新区xxx路xxx号'
),
(
    'FH202403180003',
    4,
    3,
    '互动玩具',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20toys%20balls%20and%20chew%20toys&image_size=square',
    18.50,
    5,
    92.50,
    'completed',
    '小仓鼠',
    '137****5555',
    '广州市天河区xxx大道xxx号'
),
(
    'FH202403170004',
    2,
    4,
    '猫咪零食',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cat%20treats%20snacks%20in%20packaging&image_size=square',
    15.80,
    10,
    158.00,
    'pending',
    '花花',
    '138****8888',
    '北京市朝阳区xxx街道xxx号'
),
(
    'FH202403160005',
    3,
    5,
    '宠物牵引绳',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20leash%20and%20collar&image_size=square',
    25.00,
    1,
    25.00,
    'cancelled',
    'Lily',
    '139****6666',
    '上海市浦东新区xxx路xxx号'
);

-- ============================================
-- 显示表结构
-- ============================================
SHOW TABLES;

-- ============================================
-- 验证数据
-- ============================================
SELECT '用户数据' AS info;
SELECT id, username, email, nickname, is_admin, is_active FROM users;

SELECT '宠物数据' AS info;
SELECT id, name, owner_id, likes_count, comments_count, is_featured FROM pets;

SELECT '商品数据' AS info;
SELECT id, name, price, category, is_featured FROM products;

-- ============================================
-- 使用说明
-- ============================================
/*
1. 在MySQL命令行中执行此脚本：
   mysql -u root -p < init.sql

2. 或者登录MySQL后执行：
   source /path/to/init.sql

3. 默认管理员账号：
   用户名: admin
   密码: admin123

4. 默认普通用户账号：
   用户名: user1/user2/user3
   密码: password123
*/
