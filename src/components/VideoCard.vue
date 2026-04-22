<template>
  <div class="video-card" @click="handleClick">
    <div class="video-thumbnail">
      <img :src="getThumbnail()" :alt="video.title" class="thumbnail-img" />
      <div class="video-overlay">
        <span class="play-icon">▶</span>
      </div>
      <div v-if="video.duration > 0" class="video-duration">
        {{ formatDuration(video.duration) }}
      </div>
      <div class="heat-badge">
        <span class="heat-icon">🔥</span>
        <span class="heat-value">{{ video.heat_score }}</span>
      </div>
    </div>
    <div class="video-info">
      <h3 class="video-title">{{ video.title }}</h3>
      <div class="video-meta">
        <span class="meta-item">
          <span class="meta-icon">👤</span>
          <span class="meta-text">{{ video.user?.nickname || video.user?.username || t('pet.unknownUser') }}</span>
        </span>
      </div>
      <div class="video-stats">
        <span class="stat-item">
          <span class="stat-icon">👁️</span>
          <span class="stat-value">{{ video.views_count }}</span>
        </span>
        <span class="stat-item">
          <span class="stat-icon">❤️</span>
          <span class="stat-value">{{ video.likes_count }}</span>
        </span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { Video } from '@/types'
import { getImageUrl } from '@/utils'

const props = defineProps<{
  video: Video
}>()

const emit = defineEmits<{
  (e: 'view-detail', id: number): void
}>()

const { t } = useI18n()

const getThumbnail = (): string => {
  if (props.video.thumbnail_url) {
    return getImageUrl(props.video.thumbnail_url)
  }
  const seed = props.video.id % 10
  const cachedImages = [
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20sleeping%20cat%20close%20up%20photo&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20happy%20golden%20retriever%20dog%20running%20in%20grass&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20hamster%20holding%20food%20close%20up&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20rabbit%20sitting%20in%20grass&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cozy%20soft%20cat%20bed%20round%20shape&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=premium%20dog%20food%20bag%20with%20dog%20image&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20toys%20balls%20and%20chew%20toys&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20puppy%20labrador%20close%20up&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20fluffy%20white%20kitten%20playing&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20parrot%20colorful%20bird&image_size=square'
  ]
  return cachedImages[seed]
}

const formatDuration = (seconds: number): string => {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

const handleClick = () => {
  emit('view-detail', props.video.id)
}
</script>

<style scoped>
.video-card {
  background-color: white;
  border-radius: 25px;
  overflow: hidden;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  cursor: pointer;
  border: 3px solid #f5deb3;
  display: flex;
  flex-direction: column;
}

.video-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.video-thumbnail {
  position: relative;
  width: 100%;
  padding-top: 133.33%;
  overflow: hidden;
  flex-shrink: 0;
  background-color: #1a1a2e;
}

.thumbnail-img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.video-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.video-card:hover .video-overlay {
  opacity: 1;
}

.play-icon {
  font-size: 3rem;
  color: white;
}

.video-duration {
  position: absolute;
  top: 8px;
  right: 8px;
  background-color: rgba(0, 0, 0, 0.7);
  color: white;
  padding: 3px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: bold;
}

.heat-badge {
  position: absolute;
  bottom: 8px;
  right: 8px;
  background: linear-gradient(135deg, #ff6b6b, #ffa500);
  color: white;
  padding: 3px 10px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 0.8rem;
  font-weight: bold;
  box-shadow: 0 2px 6px rgba(255, 107, 107, 0.4);
}

.heat-icon {
  font-size: 0.9rem;
}

.video-info {
  padding: 15px;
  flex-shrink: 0;
}

.video-title {
  font-size: 1rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 8px 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.video-meta {
  margin-bottom: 10px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #a0826d;
  font-size: 0.8rem;
}

.meta-icon {
  font-size: 0.9rem;
}

.meta-text {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.video-stats {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 5px;
  background-color: #fffaf0;
  padding: 5px 10px;
  border-radius: 15px;
  flex-shrink: 0;
}

.stat-icon {
  font-size: 0.9rem;
}

.stat-value {
  font-size: 0.9rem;
  font-weight: bold;
  color: #5c3a21;
}
</style>
