-- 添加用户模型新字段的迁移脚本

-- 1. 为 users 表添加新字段
ALTER TABLE users ADD COLUMN phone VARCHAR(20) NULL;
ALTER TABLE users ADD COLUMN province VARCHAR(50) NULL;
ALTER TABLE users ADD COLUMN city VARCHAR(50) NULL;
ALTER TABLE users ADD COLUMN district VARCHAR(50) NULL;
ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL;
ALTER TABLE users ADD COLUMN tagline VARCHAR(100) NULL;

-- 2. 如果还没有执行视频评论迁移脚本，也需要执行以下内容
-- 注意：如果已经执行了 migrate_add_video_comments.sql，可以跳过下面的内容

/*
-- 为 pet_videos 表添加 comments_count 字段
ALTER TABLE pet_videos ADD COLUMN comments_count INT DEFAULT 0;

-- 创建 video_comments 表
CREATE TABLE IF NOT EXISTS video_comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id INT NOT NULL,
    user_id INT NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_video_id (video_id),
    INDEX idx_user_id (user_id),
    CONSTRAINT fk_video_comments_video FOREIGN KEY (video_id) REFERENCES pet_videos (id) ON DELETE CASCADE,
    CONSTRAINT fk_video_comments_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 创建 video_views 表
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

-- 为 pet_videos 表添加 heat_score 和 views_count 字段
ALTER TABLE pet_videos ADD COLUMN heat_score INT DEFAULT 0;
ALTER TABLE pet_videos ADD COLUMN views_count INT DEFAULT 0;

-- 为 pets 表添加 views_count 和 heat_score 字段
ALTER TABLE pets ADD COLUMN views_count INT DEFAULT 0;
ALTER TABLE pets ADD COLUMN heat_score INT DEFAULT 0;

-- 创建 pet_views 表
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
*/
