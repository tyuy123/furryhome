<template>
  <div class="pet-card" @click="handleClick">
    <div class="pet-image">
      <img :src="pet.image" :alt="pet.name" class="pet-img" />
    </div>
    <div class="pet-info">
      <div class="pet-header">
        <div class="pet-avatar">
          <img :src="pet.image" :alt="pet.name" class="avatar-img" />
        </div>
        <div class="pet-details">
          <h3 class="pet-name">{{ pet.name }}</h3>
          <p class="pet-username">{{ pet.username }}</p>
        </div>
      </div>
      <div class="pet-stats">
        <div class="stat-item">
          <span class="stat-icon">💬</span>
          <span class="stat-value">{{ pet.comments }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-icon">❤️</span>
          <span class="stat-value">{{ pet.likes }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  pet: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['view-detail'])

const handleClick = () => {
  emit('view-detail', props.pet)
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
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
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
