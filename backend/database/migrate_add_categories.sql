-- ============================================
-- 数据库迁移脚本：添加分类表
-- ============================================

USE furryhome;

-- 创建分类表
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description VARCHAR(200),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 插入初始分类数据
INSERT IGNORE INTO categories (name, description) VALUES
('狗粮', '各类狗粮产品'),
('猫粮', '各类猫粮产品'),
('猫抓板', '猫抓板类用品'),
('猫砂', '猫砂类产品'),
('狗窝', '狗狗窝类产品'),
('猫窝', '猫咪窝类产品'),
('化毛膏', '猫咪化毛膏产品');

-- 显示结果
SELECT '分类表创建完成' AS info;
SELECT * FROM categories;
