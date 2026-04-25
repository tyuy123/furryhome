-- ============================================
-- FurryHome 完整数据库修复脚本
-- 修复所有缺失的表和字段
-- 执行顺序：在 MySQL 命令行中运行此脚本
-- ============================================

USE furryhome;

-- ============================================
-- 1. 确保 video_comments 表存在
-- ============================================
CREATE TABLE IF NOT EXISTS video_comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id INT NOT NULL,
    user_id INT NOT NULL,
    parent_id INT NULL,
    reply_to_user_id INT NULL,
    content TEXT NOT NULL,
    likes_count INT DEFAULT 0,
    dislikes_count INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_video_id (video_id),
    INDEX idx_user_id (user_id),
    INDEX idx_parent_id (parent_id),
    INDEX idx_reply_to_user_id (reply_to_user_id),
    CONSTRAINT fk_video_comments_video FOREIGN KEY (video_id) REFERENCES pet_videos (id) ON DELETE CASCADE,
    CONSTRAINT fk_video_comments_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 2. 确保 video_comment_likes 表存在
-- ============================================
CREATE TABLE IF NOT EXISTS video_comment_likes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    comment_id INT NOT NULL,
    user_id INT NOT NULL,
    is_like INT DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_comment_id (comment_id),
    INDEX idx_user_id (user_id),
    CONSTRAINT fk_video_comment_likes_comment FOREIGN KEY (comment_id) REFERENCES video_comments (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 3. 确保 user_follows 表存在
-- ============================================
CREATE TABLE IF NOT EXISTS user_follows (
    id INT AUTO_INCREMENT PRIMARY KEY,
    follower_id INT NOT NULL,
    following_id INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_follower_id (follower_id),
    INDEX idx_following_id (following_id),
    UNIQUE KEY uk_follower_following (follower_id, following_id),
    CONSTRAINT fk_user_follows_follower FOREIGN KEY (follower_id) REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT fk_user_follows_following FOREIGN KEY (following_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 4. 为 pet_videos 表添加缺失的字段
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

-- ============================================
-- 5. 为 users 表添加缺失的字段
-- ============================================

-- 检查并添加 background_url 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'background_url');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN background_url TEXT NULL AFTER avatar_url', 'SELECT ''background_url already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 tagline 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'tagline');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN tagline VARCHAR(100) NULL', 'SELECT ''tagline already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 following_count 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'following_count');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN following_count INT DEFAULT 0', 'SELECT ''following_count already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 follower_count 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'follower_count');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE users ADD COLUMN follower_count INT DEFAULT 0', 'SELECT ''follower_count already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 6. 为 pets 表添加缺失的字段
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
-- 7. 为 pet_comments 表添加缺失的字段
-- ============================================

-- 检查并添加 parent_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_comments' AND column_name = 'parent_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_comments ADD COLUMN parent_id INT NULL', 'SELECT ''parent_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 reply_to_user_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_comments' AND column_name = 'reply_to_user_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_comments ADD COLUMN reply_to_user_id INT NULL', 'SELECT ''reply_to_user_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加索引 idx_parent_id
SET @exist := (SELECT COUNT(*) FROM information_schema.statistics WHERE table_name = 'pet_comments' AND index_name = 'idx_parent_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE pet_comments ADD INDEX idx_parent_id (parent_id)', 'SELECT ''idx_parent_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 8. 为 video_comments 表添加缺失的字段
-- ============================================

-- 检查并添加 parent_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'video_comments' AND column_name = 'parent_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE video_comments ADD COLUMN parent_id INT NULL', 'SELECT ''parent_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加 reply_to_user_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'video_comments' AND column_name = 'reply_to_user_id');
SET @sqlstmt := IF(@exist = 0, 'ALTER TABLE video_comments ADD COLUMN reply_to_user_id INT NULL', 'SELECT ''reply_to_user_id already exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 9. 创建缺失的表（如果不存在）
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
-- 10. 更新现有数据的热度值
-- ============================================

-- 更新宠物的热度值：heat_score = views_count * 1 + likes_count * 10
UPDATE pets SET heat_score = views_count + (likes_count * 10);

-- 更新视频的热度值：heat_score = views_count * 1 + likes_count * 10
UPDATE pet_videos SET heat_score = views_count + (likes_count * 10);

-- ============================================
-- 11. 更新现有用户的关注数和粉丝数
-- ============================================

-- 计算并更新关注数
UPDATE users u
SET u.following_count = (
    SELECT COUNT(*) FROM user_follows WHERE follower_id = u.id
);

-- 计算并更新粉丝数
UPDATE users u
SET u.follower_count = (
    SELECT COUNT(*) FROM user_follows WHERE following_id = u.id
);

-- ============================================
-- 12. 验证修改结果
-- ============================================

SELECT '=== 验证结果 ===' AS info;

SELECT '=== users 表结构 ===' AS info;
DESCRIBE users;

SELECT '=== pets 表结构 ===' AS info;
DESCRIBE pets;

SELECT '=== pet_videos 表结构 ===' AS info;
DESCRIBE pet_videos;

SELECT '=== 数据验证 ===' AS info;
SELECT id, name, views_count, likes_count, comments_count, heat_score FROM pets LIMIT 5;

SELECT '数据库修复完成！' AS message;
