-- 添加热度字段和观看记录表的迁移脚本

-- 1. 为 pet_videos 表添加 heat_score 字段
ALTER TABLE pet_videos ADD COLUMN heat_score INT DEFAULT 0;

-- 2. 为 pets 表添加 views_count 和 heat_score 字段
ALTER TABLE pets ADD COLUMN views_count INT DEFAULT 0;
ALTER TABLE pets ADD COLUMN heat_score INT DEFAULT 0;

-- 3. 创建 video_views 表
CREATE TABLE IF NOT EXISTS video_views (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id INT NOT NULL,
    user_id INT NULL,
    session_id VARCHAR(100) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_video_id (video_id),
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    UNIQUE KEY uk_video_user (video_id, user_id),
    CONSTRAINT fk_video_views_video FOREIGN KEY (video_id) REFERENCES pet_videos (id) ON DELETE CASCADE,
    CONSTRAINT fk_video_views_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 注意：对于游客用户，我们使用 session_id 来跟踪，所以不能在数据库层面创建唯一约束
-- 业务逻辑层面需要处理：
-- - 已登录用户：user_id 不为空时，同一用户同一视频只能记录一次
-- - 游客用户：使用 session_id 跟踪，同一 session 同一视频只能记录一次

-- 4. 创建 pet_views 表
CREATE TABLE IF NOT EXISTS pet_views (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    user_id INT NULL,
    session_id VARCHAR(100) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_pet_id (pet_id),
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    UNIQUE KEY uk_pet_user (pet_id, user_id),
    CONSTRAINT fk_pet_views_pet FOREIGN KEY (pet_id) REFERENCES pets (id) ON DELETE CASCADE,
    CONSTRAINT fk_pet_views_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. 更新现有数据的热度值（可选）
-- 热度计算规则：
-- heat_score = views_count * 1 + likes_count * 10

-- 更新视频的热度值
UPDATE pet_videos SET heat_score = views_count + (likes_count * 10);

-- 更新宠物的热度值
UPDATE pets SET heat_score = views_count + (likes_count * 10);
