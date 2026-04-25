-- ============================================
-- FurryHome 客服系统数据库迁移脚本
-- 添加 support_sessions 和 support_messages 表
-- 执行顺序：在 MySQL 命令行中运行此脚本
-- ============================================

USE furryhome;

-- ============================================
-- 1. 会话状态枚举类型
-- ============================================

-- ============================================
-- 2. 客服会话表
-- ============================================
CREATE TABLE IF NOT EXISTS support_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    admin_id INT NULL,
    
    status ENUM('pending', 'active', 'closed') NOT NULL DEFAULT 'pending',
    
    subject VARCHAR(200) NULL COMMENT '会话主题',
    last_message_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_user_id (user_id),
    INDEX idx_admin_id (admin_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    
    CONSTRAINT fk_support_session_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT fk_support_session_admin FOREIGN KEY (admin_id) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 3. 客服消息表
-- ============================================
CREATE TABLE IF NOT EXISTS support_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    
    sender_type ENUM('user', 'admin') NOT NULL,
    sender_id INT NOT NULL,
    
    content TEXT NOT NULL,
    
    is_read TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_session_id (session_id),
    INDEX idx_sender_id (sender_id),
    INDEX idx_is_read (is_read),
    INDEX idx_created_at (created_at),
    
    CONSTRAINT fk_support_message_session FOREIGN KEY (session_id) REFERENCES support_sessions (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 4. 验证表创建结果
-- ============================================

SELECT '=== support_sessions 表结构 ===' AS info;
DESCRIBE support_sessions;

SELECT '=== support_messages 表结构 ===' AS info;
DESCRIBE support_messages;

SELECT '=== 客服系统数据库迁移完成！ ===' AS message;
