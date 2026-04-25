-- 用户关注系统和背景墙功能迁移脚本
-- 1. 创建用户关注表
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. 为 users 表添加 background_url 字段（背景墙图片）
SET @exist_col := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'background_url');
SET @sqlstmt := IF(@exist_col = 0, 'ALTER TABLE users ADD COLUMN background_url TEXT NULL AFTER avatar_url', 'SELECT ''Column exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 3. 为 users 表添加 following_count 字段（关注数）
SET @exist_col := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'following_count');
SET @sqlstmt := IF(@exist_col = 0, 'ALTER TABLE users ADD COLUMN following_count INT DEFAULT 0 AFTER tagline', 'SELECT ''Column exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 4. 为 users 表添加 follower_count 字段（粉丝数）
SET @exist_col := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'follower_count');
SET @sqlstmt := IF(@exist_col = 0, 'ALTER TABLE users ADD COLUMN follower_count INT DEFAULT 0 AFTER following_count', 'SELECT ''Column exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 5. 更新现有用户的 following_count 和 follower_count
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
