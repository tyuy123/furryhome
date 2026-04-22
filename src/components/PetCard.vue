<template>
  <div class="pet-card" @click="handleClick">
    <div class="pet-image">
      <img :src="getImage()" :alt="pet.name || petData?.name" class="pet-img" />
      <div class="heat-badge">
        <span class="heat-icon">🔥</span>
        <span class="heat-value">{{ getHeatScore() }}</span>
      </div>
    </div>
    <div class="pet-info">
      <div class="pet-header">
        <div class="pet-avatar">
          <img :src="getAvatar()" :alt="getUsername()" class="avatar-img" v-if="getAvatar()" />
          <div class="avatar-placeholder" v-else>
            <span class="avatar-text">{{ getInitial() }}</span>
          </div>
        </div>
        <div class="pet-details">
          <h3 class="pet-name">{{ pet.name || petData?.name }}</h3>
          <p class="pet-username">{{ getUsername() }}</p>
        </div>
      </div>
      <div class="pet-stats">
        <div class="stat-item">
          <span class="stat-icon">👁️</span>
          <span class="stat-value">{{ getViewsCount() }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-icon">💬</span>
          <span class="stat-value">{{ getCommentsCount() }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-icon">❤️</span>
          <span class="stat-value">{{ getLikesCount() }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Pet } from '@/types'
import { getImageUrl } from '@/utils'

const props = defineProps<{
  pet?: Pet
  petData?: {
    id: number
    name: string
    username?: string
    likes?: number
    comments?: number
    image?: string
    image_url?: string
    views_count?: number
    comments_count?: number
    likes_count?: number
    heat_score?: number
  }
}>()

const emit = defineEmits<{
  (e: 'view-detail', id: number): void
}>()

const getImage = (): string => {
  if (props.pet?.image_url) {
    return getImageUrl(props.pet.image_url)
  }
  if (props.petData?.image) {
    return props.petData.image
  }
  if (props.petData?.image_url) {
    return getImageUrl(props.petData.image_url)
  }
  return ''
}

const getHeatScore = (): number => {
  if (props.pet?.heat_score !== undefined) {
    return props.pet.heat_score
  }
  if (props.petData?.heat_score !== undefined) {
    return props.petData.heat_score
  }
  return 0
}

const getLikesCount = (): number => {
  if (props.pet?.likes_count !== undefined) {
    return props.pet.likes_count
  }
  if (props.petData?.likes_count !== undefined) {
    return props.petData.likes_count
  }
  if (props.petData?.likes !== undefined) {
    return props.petData.likes
  }
  return 0
}

const getViewsCount = (): number => {
  if (props.pet?.views_count !== undefined) {
    return props.pet.views_count
  }
  if (props.petData?.views_count !== undefined) {
    return props.petData.views_count
  }
  return 0
}

const getCommentsCount = (): number => {
  if (props.pet?.comments_count !== undefined) {
    return props.pet.comments_count
  }
  if (props.petData?.comments_count !== undefined) {
    return props.petData.comments_count
  }
  if (props.petData?.comments !== undefined) {
    return props.petData.comments
  }
  return 0
}

const getAvatar = (): string => {
  if (props.pet?.owner?.avatar_url) {
    return getImageUrl(props.pet.owner.avatar_url)
  }
  return ''
}

const getInitial = (): string => {
  const username = getUsername()
  return username ? username.charAt(0).toUpperCase() : 'U'
}

const getUsername = (): string => {
  if (props.pet?.owner?.nickname) {
    return props.pet.owner.nickname
  }
  if (props.pet?.owner?.username) {
    return props.pet.owner.username
  }
  if (props.petData?.username) {
    return props.petData.username
  }
  return '未知用户'
}

const handleClick = () => {
  const id = props.pet?.id || props.petData?.id
  if (id !== undefined) {
    emit('view-detail', id)
  }
}
</script>

<style scoped>
.pet-card {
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

.pet-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.pet-image {
  position: relative;
  width: 100%;
  aspect-ratio: 1/1;
  overflow: hidden;
  flex-shrink: 0;
}

.pet-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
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

.pet-info {
  padding: 15px;
  flex-shrink: 0;
}

.pet-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.pet-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  overflow: hidden;
  border: 2px solid #ffdab9;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #add8e6, #87ceeb);
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  color: #5c3a21;
  font-weight: bold;
  font-size: 1rem;
}

.pet-details {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.pet-name {
  font-size: 1rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pet-username {
  font-size: 0.8rem;
  color: #a0826d;
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pet-stats {
  display: flex;
  justify-content: space-between;
  gap: 8px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
  background-color: #fffaf0;
  padding: 4px 8px;
  border-radius: 12px;
  flex-shrink: 0;
}

.stat-icon {
  font-size: 0.8rem;
}

.stat-value {
  font-size: 0.85rem;
  font-weight: bold;
  color: #5c3a21;
}
</style>
