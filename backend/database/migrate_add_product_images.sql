-- ============================================
-- 数据库迁移脚本：添加商品多图字段
-- ============================================

USE furryhome;

-- 为 products 表添加 images 字段（存储逗号分隔的图片URL列表）
ALTER TABLE products ADD COLUMN IF NOT EXISTS images TEXT COMMENT '多图URL列表，逗号分隔' AFTER image_url;

-- 显示结果
SELECT '商品多图字段添加完成' AS info;
DESCRIBE products;
