-- 为 video_comments 表添加二级评论功能的字段

-- 1. 添加 parent_id 字段（父评论ID，NULL表示一级评论）
ALTER TABLE video_comments ADD COLUMN parent_id INT NULL AFTER user_id;

-- 2. 添加 reply_to_user_id 字段（回复的用户ID，用于显示"A 回复 B"）
ALTER TABLE video_comments ADD COLUMN reply_to_user_id INT NULL AFTER parent_id;

-- 3. 添加索引
ALTER TABLE video_comments ADD INDEX idx_parent_id (parent_id);
ALTER TABLE video_comments ADD INDEX idx_reply_to_user_id (reply_to_user_id);

-- 4. 添加外键约束
ALTER TABLE video_comments ADD CONSTRAINT fk_video_comments_parent 
    FOREIGN KEY (parent_id) REFERENCES video_comments (id) ON DELETE CASCADE;

ALTER TABLE video_comments ADD CONSTRAINT fk_video_comments_reply_to_user 
    FOREIGN KEY (reply_to_user_id) REFERENCES users (id) ON DELETE SET NULL;

-- 5. 为 pet_comments 表也添加相同的字段（如果存在的话）
-- 先检查表是否存在，如果存在则添加字段
SET @exist := (SELECT COUNT(*) FROM information_schema.tables WHERE table_name = 'pet_comments');
SET @sqlstmt := IF(@exist > 0, 'ALTER TABLE pet_comments ADD COLUMN parent_id INT NULL AFTER user_id', 'SELECT ''pet_comments not exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @sqlstmt := IF(@exist > 0, 'ALTER TABLE pet_comments ADD COLUMN reply_to_user_id INT NULL AFTER parent_id', 'SELECT ''pet_comments not exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @sqlstmt := IF(@exist > 0, 'ALTER TABLE pet_comments ADD INDEX idx_parent_id (parent_id)', 'SELECT ''pet_comments not exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @sqlstmt := IF(@exist > 0, 'ALTER TABLE pet_comments ADD INDEX idx_reply_to_user_id (reply_to_user_id)', 'SELECT ''pet_comments not exists''');
PREPARE stmt FROM @sqlstmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;
