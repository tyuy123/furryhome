-- 为评论添加喜欢/讨厌功能
-- 1. 创建视频评论喜欢表
CREATE TABLE IF NOT EXISTS video_comment_likes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    comment_id INT NOT NULL,
    user_id INT NOT NULL,
    is_like INT DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_comment_id (comment_id),
    INDEX idx_user_id (user_id),
    UNIQUE KEY uk_comment_user (comment_id, user_id),
    CONSTRAINT fk_video_comment_likes_comment FOREIGN KEY (comment_id) REFERENCES video_comments (id) ON DELETE CASCADE,
    CONSTRAINT fk_video_comment_likes_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. 创建宠物评论喜欢表
CREATE TABLE IF NOT EXISTS pet_comment_likes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    comment_id INT NOT NULL,
    user_id INT NOT NULL,
    is_like INT DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_comment_id (comment_id),
    INDEX idx_user_id (user_id),
    UNIQUE KEY uk_comment_user (comment_id, user_id),
    CONSTRAINT fk_pet_comment_likes_comment FOREIGN KEY (comment_id) REFERENCES pet_comments (id) ON DELETE CASCADE,
    CONSTRAINT fk_pet_comment_likes_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. 为 video_comments 表添加 likes_count 和 dislikes_count 字段
SET @exist_col := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'video_comments' AND column_name = 'likes_count');
SET @sqlstmt := IF(@exist_col = 0, 'ALTER TABLE video_comments ADD COLUMN likes_count INT DEFAULT 0 AFTER content', 'SELECT ''Column exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @exist_col := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'video_comments' AND column_name = 'dislikes_count');
SET @sqlstmt := IF(@exist_col = 0, 'ALTER TABLE video_comments ADD COLUMN dislikes_count INT DEFAULT 0 AFTER likes_count', 'SELECT ''Column exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 4. 为 pet_comments 表添加 likes_count 和 dislikes_count 字段
SET @exist_col := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_comments' AND column_name = 'likes_count');
SET @sqlstmt := IF(@exist_col = 0, 'ALTER TABLE pet_comments ADD COLUMN likes_count INT DEFAULT 0 AFTER content', 'SELECT ''Column exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @exist_col := (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pet_comments' AND column_name = 'dislikes_count');
SET @sqlstmt := IF(@exist_col = 0, 'ALTER TABLE pet_comments ADD COLUMN dislikes_count INT DEFAULT 0 AFTER likes_count', 'SELECT ''Column exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;
