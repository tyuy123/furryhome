-- ============================================
-- 添加缺失的数据库列
-- 修复 pet_videos 表缺少 heat_score 和 comments_count 列的问题
-- ============================================

USE furryhome;

-- 1. 为 pet_videos 表添加缺失的列
-- 检查列是否存在，如果不存在则添加

-- 添加 comments_count 列
ALTER TABLE pet_videos ADD COLUMN IF NOT EXISTS comments_count INT DEFAULT 0;

-- 添加 heat_score 列
ALTER TABLE pet_videos ADD COLUMN IF NOT EXISTS heat_score INT DEFAULT 0;

-- 2. 为 pets 表添加缺失的列（如果不存在）
ALTER TABLE pets ADD COLUMN IF NOT EXISTS views_count INT DEFAULT 0;
ALTER TABLE pets ADD COLUMN IF NOT EXISTS heat_score INT DEFAULT 0;

-- 3. 更新现有数据的热度值
-- 热度计算规则：heat_score = views_count * 1 + likes_count * 10

-- 更新视频的热度值
UPDATE pet_videos SET heat_score = views_count + (likes_count * 10);

-- 更新宠物的热度值
UPDATE pets SET heat_score = views_count + (likes_count * 10);

-- 4. 验证修改结果
SELECT 'pet_videos 表结构' AS info;
DESCRIBE pet_videos;

SELECT 'pets 表结构' AS info;
DESCRIBE pets;

SELECT '数据验证' AS info;
SELECT id, title, views_count, likes_count, comments_count, heat_score FROM pet_videos LIMIT 5;
SELECT id, name, views_count, likes_count, comments_count, heat_score FROM pets LIMIT 5;
