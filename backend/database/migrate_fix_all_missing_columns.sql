-- ============================================
-- FurryHome 数据库完整修复脚本
-- 添加所有缺失的数据库字段
-- ============================================

USE furryhome;

-- ============================================
-- 1. 为 users 表添加缺失的字段
-- ============================================

-- 检查并添加 phone 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'phone');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN phone VARCHAR(20) NULL', 'SELECT ''phone already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 province 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'province');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN province VARCHAR(50) NULL', 'SELECT ''province already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 city 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'city');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN city VARCHAR(50) NULL', 'SELECT ''city already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 district 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'district');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN district VARCHAR(50) NULL', 'SELECT ''district already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 address 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'address');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL', 'SELECT ''address already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 tagline 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'tagline');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN tagline VARCHAR(100) NULL', 'SELECT ''tagline already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 2. 为 pet_videos 表添加缺失的字段
-- ============================================

-- 检查并添加 heat_score 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_videos' AND column_name = 'heat_score');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_videos ADD COLUMN heat_score INT DEFAULT 0', 'SELECT ''heat_score already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 comments_count 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_videos' AND column_name = 'comments_count');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_videos ADD COLUMN comments_count INT DEFAULT 0', 'SELECT ''comments_count already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 views_count 字段（如果不存在）
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_videos' AND column_name = 'views_count');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_videos ADD COLUMN views_count INT DEFAULT 0', 'SELECT ''views_count already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 3. 为 pets 表添加缺失的字段
-- ============================================

-- 检查并添加 views_count 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pets' AND column_name = 'views_count');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pets ADD COLUMN views_count INT DEFAULT 0', 'SELECT ''views_count already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 heat_score 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pets' AND column_name = 'heat_score');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pets ADD COLUMN heat_score INT DEFAULT 0', 'SELECT ''heat_score already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 4. 为 pet_comments 表添加缺失的二级评论字段
-- ============================================

-- 检查并添加 parent_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_comments' AND column_name = 'parent_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_comments ADD COLUMN parent_id INT NULL AFTER user_id', 'SELECT ''parent_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 reply_to_user_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_comments' AND column_name = 'reply_to_user_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_comments ADD COLUMN reply_to_user_id INT NULL AFTER parent_id', 'SELECT ''reply_to_user_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加索引 idx_parent_id
SET @exist := (SELECT COUNT(*) FROM information_schema.statistics WHERE table_name = 'pet_comments' AND index_name = 'idx_parent_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_comments ADD INDEX idx_parent_id (parent_id)', 'SELECT ''idx_parent_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加索引 idx_reply_to_user_id
SET @exist := (SELECT COUNT(*) FROM information_schema.statistics WHERE table_name = 'pet_comments' AND index_name = 'idx_reply_to_user_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_comments ADD INDEX idx_reply_to_user_id (reply_to_user_id)', 'SELECT ''idx_reply_to_user_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 5. 为 video_comments 表添加缺失的二级评论字段
-- ============================================

-- 检查并添加 parent_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'video_comments' AND column_name = 'parent_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE video_comments ADD COLUMN parent_id INT NULL AFTER user_id', 'SELECT ''parent_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 reply_to_user_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'video_comments' AND column_name = 'reply_to_user_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE video_comments ADD COLUMN reply_to_user_id INT NULL AFTER parent_id', 'SELECT ''reply_to_user_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加索引 idx_parent_id
SET @exist := (SELECT COUNT(*) FROM information_schema.statistics WHERE table_name = 'video_comments' AND index_name = 'idx_parent_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE video_comments ADD INDEX idx_parent_id (parent_id)', 'SELECT ''idx_parent_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加索引 idx_reply_to_user_id
SET @exist := (SELECT COUNT(*) FROM information_schema.statistics WHERE table_name = 'video_comments' AND index_name = 'idx_reply_to_user_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE video_comments ADD INDEX idx_reply_to_user_id (reply_to_user_id)', 'SELECT ''idx_reply_to_user_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 6. 创建缺失的表（如果不存在）
-- ============================================

-- 创建 pet_views 表（如果不存在）
CREATE TABLE IF NOT EXISTS pet_views (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    user_id INT NULL,
    session_id VARCHAR(100) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_pet_id (pet_id),
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    CONSTRAINT fk_pet_views_pet FOREIGN KEY (pet_id) REFERENCES pets (id) ON DELETE CASCADE,
    CONSTRAINT fk_pet_views_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 创建 video_views 表（如果不存在）
CREATE TABLE IF NOT EXISTS video_views (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id INT NOT NULL,
    user_id INT NULL,
    session_id VARCHAR(100) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_video_id (video_id),
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    CONSTRAINT fk_video_views_video FOREIGN KEY (video_id) REFERENCES pet_videos (id) ON DELETE CASCADE,
    CONSTRAINT fk_video_views_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 7. 更新现有数据的热度值
-- ============================================

-- 更新宠物的热度值：heat_score = views_count * 1 + likes_count * 10
UPDATE pets SET heat_score = views_count + (likes_count * 10);

-- 更新视频的热度值：heat_score = views_count * 1 + likes_count * 10
UPDATE pet_videos SET heat_score = views_count + (likes_count * 10);

-- ============================================
-- 8. 验证修改结果
-- ============================================

SELECT '=== users 表结构 ===' AS info;
DESCRIBE users;

SELECT '=== pets 表结构 ===' AS info;
DESCRIBE pets;

SELECT '=== pet_videos 表结构 ===' AS info;
DESCRIBE pet_videos;

SELECT '=== pet_comments 表结构 ===' AS info;
DESCRIBE pet_comments;

SELECT '=== video_comments 表结构 ===' AS info;
DESCRIBE video_comments;

SELECT '=== 数据验证 ===' AS info;
SELECT id, name, views_count, likes_count, comments_count, heat_score FROM pets LIMIT 5;
SELECT id, title, views_count, likes_count, comments_count, heat_score FROM pet_videos LIMIT 5;

SELECT '数据库修复完成！' AS message;
