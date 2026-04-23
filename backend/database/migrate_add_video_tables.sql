-- ============================================
-- Pet Video System Migration
-- 添加视频相关表
-- ============================================

USE furryhome;

-- 创建视频表
CREATE TABLE IF NOT EXISTS pet_videos (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    video_url TEXT NOT NULL,
    thumbnail_url TEXT,
    user_id INT NOT NULL,
    pet_id INT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    review_comment TEXT,
    review_by INT NULL,
    reviewed_at DATETIME NULL,
    likes_count INT DEFAULT 0,
    views_count INT DEFAULT 0,
    duration INT DEFAULT 0,
    file_size INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_pet_id (pet_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE SET NULL,
    FOREIGN KEY (review_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 创建视频点赞表
CREATE TABLE IF NOT EXISTS video_likes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    video_id INT NOT NULL,
    user_id INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_video_user (video_id, user_id),
    INDEX idx_video_id (video_id),
    INDEX idx_user_id (user_id),
    FOREIGN KEY (video_id) REFERENCES pet_videos(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 插入完成提示
SELECT 'Pet Video tables created successfully!' as message;
