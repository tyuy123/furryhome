-- ============================================
-- FurryHome 评价系统数据库迁移脚本
-- 添加 product_reviews 表和追评字段
-- 执行顺序：在 MySQL 命令行中运行此脚本
-- ============================================

USE furryhome;

-- ============================================
-- 1. 确保 product_reviews 表存在
-- ============================================
CREATE TABLE IF NOT EXISTS product_reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    user_id INT NOT NULL,
    
    rating SMALLINT NOT NULL COMMENT '评分：1-5星',
    content TEXT COMMENT '评价内容',
    images TEXT COMMENT '评价图片，逗号分隔',
    is_anonymous TINYINT(1) DEFAULT 0 COMMENT '是否匿名',
    
    like_count INT DEFAULT 0 COMMENT '点赞数',
    reply_count INT DEFAULT 0 COMMENT '回复数',
    
    is_visible TINYINT(1) DEFAULT 1 COMMENT '是否显示',
    is_deleted TINYINT(1) DEFAULT 0 COMMENT '是否删除',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- 追评字段
    follow_content TEXT COMMENT '追评内容',
    follow_images TEXT COMMENT '追评图片，逗号分隔',
    follow_created_at DATETIME COMMENT '追评时间',
    has_follow TINYINT(1) DEFAULT 0 COMMENT '是否有追评',
    
    INDEX idx_order_id (order_id),
    INDEX idx_product_id (product_id),
    INDEX idx_user_id (user_id),
    INDEX idx_is_visible (is_visible),
    INDEX idx_is_deleted (is_deleted),
    INDEX idx_created_at (created_at),
    
    CONSTRAINT fk_review_order FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE,
    CONSTRAINT fk_review_product FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE CASCADE,
    CONSTRAINT fk_review_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 2. 为现有 product_reviews 表添加追评字段（如果不存在）
-- ============================================

-- 检查并添加 follow_content 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'product_reviews' AND column_name = 'follow_content');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE product_reviews ADD COLUMN follow_content TEXT NULL', 'SELECT ''follow_content already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 follow_images 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'product_reviews' AND column_name = 'follow_images');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE product_reviews ADD COLUMN follow_images TEXT NULL', 'SELECT ''follow_images already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 follow_created_at 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'product_reviews' AND column_name = 'follow_created_at');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE product_reviews ADD COLUMN follow_created_at DATETIME NULL', 'SELECT ''follow_created_at already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 has_follow 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'product_reviews' AND column_name = 'has_follow');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE product_reviews ADD COLUMN has_follow TINYINT(1) DEFAULT 0', 'SELECT ''has_follow already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 3. 验证修改结果
-- ============================================

SELECT '=== product_reviews 表结构 ===' AS info;
DESCRIBE product_reviews;

SELECT '=== 数据库迁移完成！ ===' AS message;
