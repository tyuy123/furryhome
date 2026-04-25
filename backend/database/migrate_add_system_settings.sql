-- ============================================
-- 添加系统设置表 (system_settings)
-- ============================================

USE furryhome;

CREATE TABLE IF NOT EXISTS system_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    `key` VARCHAR(100) NOT NULL UNIQUE,
    `value` TEXT NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_key (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 插入默认设置（只有不存在时才插入，不覆盖已有设置）
INSERT IGNORE INTO system_settings (`key`, `value`, description) VALUES
('log_info_enabled', 'false', '是否开启 info.log 日志记录'),
('log_request_enabled', 'false', '是否开启 request.log 请求日志记录');

-- 显示结果
SHOW TABLES;
SELECT * FROM system_settings;
