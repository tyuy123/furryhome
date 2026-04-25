<template>
  <div class="virtual-pet-page">
    <div class="page-header">
      <h1 class="page-title">🐱 我的虚拟宠物</h1>
      <p class="page-subtitle">养一只可爱的虚拟宠物吧~</p>
    </div>

    <div v-if="loading" class="loading-container">
      <div class="loading-spinner"></div>
      <span>加载中...</span>
    </div>

    <div v-else-if="!pet" class="adopt-section">
      <div class="pet-preview-card">
        <div class="preview-image-container">
          <div class="preview-cat">
            <img 
              :src="previewCatImage" 
              alt="可爱的猫咪" 
              class="preview-cat-img"
              @error="onPreviewImageError"
            />
            <div class="preview-overlay">
              <span class="preview-emoji">🐱</span>
            </div>
          </div>
        </div>
        <div class="preview-info">
          <h2 class="preview-title">一只可爱的小橘猫</h2>
          <p class="preview-desc">
            这是一只可爱的小橘猫，它会每天陪伴着你。<br />
            记得每天给它喂食哦，不然它会饿坏的！
          </p>
          <div class="preview-stats">
            <div class="stat-box">
              <div class="stat-icon">🍖</div>
              <div class="stat-text">
                <div class="stat-label">初始饱食度</div>
                <div class="stat-value">80/100</div>
              </div>
            </div>
            <div class="stat-box">
              <div class="stat-icon">⏱️</div>
              <div class="stat-text">
                <div class="stat-label">每分钟下降</div>
                <div class="stat-value">1 点</div>
              </div>
            </div>
          </div>
          
          <div class="adopt-form">
            <input 
              v-model="adoptName" 
              type="text" 
              placeholder="给它起个名字吧（可选）" 
              class="name-input"
              maxlength="20"
            />
            <button 
              class="btn btn-adopt" 
              @click="handleAdopt"
              :disabled="adopting"
            >
              <span v-if="adopting">
                <span class="btn-loading"></span>
                领养中...
              </span>
              <span v-else>🎉 领养它！</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="pet-section">
      <div class="pet-main-card">
        <div class="pet-header-bar">
          <div class="pet-info-left">
            <div class="pet-avatar-badge">
              <span class="pet-icon">🐱</span>
            </div>
            <div class="pet-name-area">
              <h2 class="pet-name">{{ pet.name }}</h2>
              <button class="btn-rename" @click="showRenameModal = true">✏️ 改名</button>
            </div>
          </div>
          <div class="pet-status-badge" :class="pet.hunger_status">
            <span class="status-icon">{{ getStatusIcon(pet.hunger_status) }}</span>
            <span class="status-text">{{ getStatusText(pet.hunger_status) }}</span>
          </div>
        </div>

        <div class="hunger-section">
          <div class="hunger-header">
            <span class="hunger-label">饱食度</span>
            <span class="hunger-value">{{ currentHunger }}/100</span>
          </div>
          <div class="hunger-progress">
            <div 
              class="hunger-bar-fill" 
              :class="pet.hunger_status"
              :style="{ width: `${currentHunger}%` }"
            >
              <div class="hunger-bar-glow"></div>
            </div>
          </div>
          <div class="hunger-hint">
            <span v-if="pet.hunger_status === 'hungry'" class="hint-hungry">
              ⚠️ 宠物很饿了，快喂食！
            </span>
            <span v-else-if="pet.hunger_status === 'full'" class="hint-full">
              😋 宠物吃得很饱~
            </span>
            <span v-else-if="pet.is_dead" class="hint-dead">
              💀 宠物已经饿死了...
            </span>
            <span v-else class="hint-normal">
              ⏰ 每分钟下降 1 点饱食度
            </span>
          </div>
        </div>

        <div class="pet-display-section">
          <div 
            class="pet-image-container" 
            :class="[petAnimationClass, `status-${pet.hunger_status}`]"
            @click="handlePetClick"
          >
            <div class="pet-image-frame">
              <img 
                :src="petImage" 
                :alt="pet.name" 
                class="pet-image"
                @error="onPetImageError"
              />
              <div class="pet-image-overlay" :class="`overlay-${pet.hunger_status}`">
                <transition name="fade">
                  <div v-if="showMeowBubble" class="speech-bubble">
                    <span class="bubble-text">喵~</span>
                  </div>
                </transition>
                <transition name="heart-fade">
                  <div v-if="showLoveEffect" class="love-bubbles">
                    <span class="bubble-heart h1">❤️</span>
                    <span class="bubble-heart h2">💕</span>
                    <span class="bubble-heart h3">💖</span>
                  </div>
                </transition>
              </div>
              <div class="status-indicators">
                <div v-if="pet.hunger_status === 'full' && !pet.is_dead" class="status-tag sleep-tag">
                  <span class="tag-icon">💤</span>
                  <span class="tag-text">熟睡中</span>
                </div>
                <div v-if="pet.hunger_status === 'hungry' && !pet.is_dead" class="status-tag hungry-tag">
                  <span class="tag-icon">💔</span>
                  <span class="tag-text">好饿</span>
                </div>
                <div v-if="pet.is_dead" class="status-tag dead-tag">
                  <span class="tag-icon">😇</span>
                  <span class="tag-text">去了喵星</span>
                </div>
                <div v-if="isPetting" class="status-tag happy-tag">
                  <span class="tag-icon">🥰</span>
                  <span class="tag-text">开心</span>
                </div>
              </div>
            </div>
          </div>

          <div class="action-buttons">
            <button 
              v-if="!pet.is_dead"
              class="btn btn-feed" 
              @click="handleFeed"
              :disabled="feeding || !pet.can_feed"
            >
              <span class="btn-icon">🍖</span>
              <span class="btn-text">喂食</span>
              <span class="btn-subtitle">(消耗1份猫粮)</span>
            </button>
            
            <button 
              v-if="pet.is_dead"
              class="btn btn-revive" 
              @click="handleRevive"
              :disabled="reviving"
            >
              <span class="btn-icon">🔄</span>
              <span v-if="reviving" class="btn-text">处理中...</span>
              <span v-else class="btn-text">重新领养</span>
            </button>
          </div>
        </div>
      </div>

      <div class="tips-card">
        <h3 class="tips-title">📖 饲养指南</h3>
        <div class="tips-grid">
          <div class="tip-card">
            <div class="tip-icon-box">🍗</div>
            <div class="tip-content">
              <div class="tip-title">喂食</div>
              <div class="tip-desc">点击喂食按钮，每次消耗1份猫粮，增加20点饱食度</div>
            </div>
          </div>
          <div class="tip-card">
            <div class="tip-icon-box">⏱️</div>
            <div class="tip-content">
              <div class="tip-title">饱食度</div>
              <div class="tip-desc">每分钟自动下降1点，0点时宠物会饿死</div>
            </div>
          </div>
          <div class="tip-card">
            <div class="tip-icon-box">💕</div>
            <div class="tip-content">
              <div class="tip-title">互动</div>
              <div class="tip-desc">饱腹状态下点击宠物，它会开心地撒娇</div>
            </div>
          </div>
          <div class="tip-card">
            <div class="tip-icon-box">🛒</div>
            <div class="tip-content">
              <div class="tip-title">猫粮</div>
              <div class="tip-desc">去商城购买虚拟猫粮（暂免费提供）</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showRenameModal" class="modal-overlay" @click.self="showRenameModal = false">
      <div class="modal-card">
        <h3 class="modal-title">给宠物改名</h3>
        <input 
          v-model="newName" 
          type="text" 
          placeholder="输入新名字" 
          class="modal-input"
          maxlength="20"
          @keyup.enter="handleRename"
        />
        <div class="modal-actions">
          <button class="btn-modal btn-cancel" @click="showRenameModal = false">取消</button>
          <button class="btn-modal btn-confirm" @click="handleRename" :disabled="renaming">
            <span v-if="renaming">保存中...</span>
            <span v-else>确定</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { 
  getMyPet, 
  adoptPet, 
  feedPet, 
  renamePet, 
  revivePet,
  type VirtualPetDetail 
} from '@/api/virtualPet'

const loading = ref(true)
const pet = ref<VirtualPetDetail | null>(null)
const currentHunger = ref(80)

const adopting = ref(false)
const feeding = ref(false)
const reviving = ref(false)
const renaming = ref(false)

const adoptName = ref('')
const newName = ref('')
const showRenameModal = ref(false)

const petAnimationClass = ref('')
const showMeowBubble = ref(false)
const showLoveEffect = ref(false)
const isPetting = ref(false)

const catImages = ref<{ [key: string]: string }>({})
const previewCatImage = ref('https://placekitten.com/400/400')
const fallbackImage = 'https://placekitten.com/400/400'

let hungerTimer: number | null = null
let meowTimer: number | null = null

const petImage = computed(() => {
  if (!pet.value) return previewCatImage.value
  const status = pet.value.hunger_status
  return catImages.value[status] || catImages.value['normal'] || previewCatImage.value
})

const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    full: '饱腹',
    normal: '正常',
    hungry: '饥饿',
    dead: '饿死'
  }
  return statusMap[status] || '未知'
}

const getStatusIcon = (status: string) => {
  const iconMap: Record<string, string> = {
    full: '😋',
    normal: '😊',
    hungry: '😿',
    dead: '💀'
  }
  return iconMap[status] || '🐱'
}

const fetchCatImages = async () => {
  const statuses = ['normal', 'full', 'hungry', 'dead']
  for (const status of statuses) {
    try {
      const response = await fetch('https://api.thecatapi.com/v1/images/search')
      const data = await response.json()
      if (data[0]?.url) {
        catImages.value[status] = data[0].url
      }
    } catch (error) {
      console.error('Failed to fetch cat image:', error)
      catImages.value[status] = `https://placekitten.com/40${statuses.indexOf(status)}/40${statuses.indexOf(status)}`
    }
  }
}

const onPreviewImageError = () => {
  previewCatImage.value = fallbackImage
}

const onPetImageError = () => {
  const status = pet.value?.hunger_status || 'normal'
  catImages.value[status] = fallbackImage
}

const triggerMeow = () => {
  showMeowBubble.value = true
  setTimeout(() => {
    showMeowBubble.value = false
  }, 2000)
}

const triggerLoveEffect = () => {
  showLoveEffect.value = true
  setTimeout(() => {
    showLoveEffect.value = false
  }, 2000)
}

const handlePetClick = () => {
  if (!pet.value) return
  
  if (pet.value.is_dead) {
    return
  }
  
  if (pet.value.hunger_status === 'full') {
    triggerLoveEffect()
    petAnimationClass.value = 'animate-happy'
    isPetting.value = true
    setTimeout(() => {
      petAnimationClass.value = ''
      isPetting.value = false
    }, 2000)
  } else if (pet.value.hunger_status === 'hungry') {
    triggerMeow()
    petAnimationClass.value = 'animate-hungry'
    setTimeout(() => {
      petAnimationClass.value = ''
    }, 1000)
  } else {
    triggerMeow()
    petAnimationClass.value = 'animate-idle'
    setTimeout(() => {
      petAnimationClass.value = ''
    }, 500)
  }
}

const fetchPet = async () => {
  try {
    const result = await getMyPet()
    pet.value = result
    if (result) {
      currentHunger.value = result.hunger
    }
  } catch (error) {
    console.error('Failed to fetch pet:', error)
  } finally {
    loading.value = false
  }
}

const handleAdopt = async () => {
  if (adopting.value) return
  
  adopting.value = true
  try {
    const result = await adoptPet(adoptName.value || undefined)
    if (result.success && result.pet) {
      pet.value = result.pet as VirtualPetDetail
      currentHunger.value = result.pet.hunger
      alert('领养成功！你的宠物正在等你~')
    } else {
      alert(result.message)
    }
  } catch (error) {
    console.error('Failed to adopt:', error)
    alert('领养失败，请稍后重试')
  } finally {
    adopting.value = false
  }
}

const handleFeed = async () => {
  if (feeding.value || !pet.value || pet.value.is_dead) return
  
  feeding.value = true
  try {
    const result = await feedPet(1)
    if (result.success) {
      currentHunger.value = result.hunger_after
      if (pet.value) {
        pet.value.hunger = result.hunger_after
        pet.value.hunger_status = result.hunger_status as any
      }
      alert(result.message)
      
      if (result.hunger_status === 'full') {
        triggerLoveEffect()
      }
    }
  } catch (error) {
    console.error('Failed to feed:', error)
    alert('喂食失败，请稍后重试')
  } finally {
    feeding.value = false
  }
}

const handleRename = async () => {
  if (renaming.value || !newName.value.trim()) return
  
  renaming.value = true
  try {
    await renamePet(newName.value.trim())
    if (pet.value) {
      pet.value.name = newName.value.trim()
    }
    showRenameModal.value = false
    newName.value = ''
    alert('改名成功！')
  } catch (error) {
    console.error('Failed to rename:', error)
    alert('改名失败，请稍后重试')
  } finally {
    renaming.value = false
  }
}

const handleRevive = async () => {
  if (reviving.value) return
  
  if (!confirm('确定要重新领养吗？当前宠物记录将被清除。')) {
    return
  }
  
  reviving.value = true
  try {
    await revivePet()
    pet.value = null
    await fetchCatImages()
    alert('已清除，可以重新领养了！')
  } catch (error) {
    console.error('Failed to revive:', error)
    alert('操作失败，请稍后重试')
  } finally {
    reviving.value = false
  }
}

const startHungerTimer = () => {
  if (hungerTimer) {
    clearInterval(hungerTimer)
  }
  
  hungerTimer = window.setInterval(() => {
    if (pet.value && !pet.value.is_dead && currentHunger.value > 0) {
      currentHunger.value = Math.max(0, currentHunger.value - 1)
      
      if (currentHunger.value === 0) {
        pet.value.is_dead = true
        pet.value.hunger_status = 'dead'
      } else if (currentHunger.value < 20) {
        pet.value.hunger_status = 'hungry'
      } else if (currentHunger.value < 80) {
        pet.value.hunger_status = 'normal'
      } else {
        pet.value.hunger_status = 'full'
      }
    }
  }, 60000)
}

const startMeowTimer = () => {
  if (meowTimer) {
    clearInterval(meowTimer)
  }
  
  meowTimer = window.setInterval(() => {
    if (pet.value && !pet.value.is_dead && Math.random() > 0.7) {
      triggerMeow()
    }
  }, 30000)
}

watch(() => showRenameModal.value, (val) => {
  if (val && pet.value) {
    newName.value = pet.value.name
  }
})

onMounted(async () => {
  await fetchCatImages()
  await fetchPet()
  startHungerTimer()
  startMeowTimer()
})

onUnmounted(() => {
  if (hungerTimer) {
    clearInterval(hungerTimer)
  }
  if (meowTimer) {
    clearInterval(meowTimer)
  }
})
</script>

<style scoped>
.virtual-pet-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #f5576c 75%, #ffecd2 100%);
  padding: 40px 20px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 2.5rem;
  font-weight: bold;
  color: white;
  margin: 0 0 10px 0;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
}

.page-subtitle {
  font-size: 1.1rem;
  color: rgba(255, 255, 255, 0.9);
  margin: 0;
  text-shadow: 0 1px 5px rgba(0, 0, 0, 0.1);
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 15px;
  color: white;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.adopt-section {
  max-width: 900px;
  margin: 0 auto;
}

.pet-preview-card {
  display: flex;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 30px;
  padding: 0;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
  overflow: hidden;
}

.preview-image-container {
  flex: 1;
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  min-height: 400px;
}

.preview-cat {
  position: relative;
  width: 300px;
  height: 300px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  border: 5px solid white;
}

.preview-cat-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.3), transparent 60%);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding-bottom: 30px;
}

.preview-emoji {
  font-size: 3rem;
  animation: bounce 1s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.preview-info {
  flex: 1;
  padding: 50px 40px;
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.preview-title {
  font-size: 1.8rem;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.preview-desc {
  font-size: 1rem;
  color: #666;
  line-height: 1.8;
  margin: 0;
}

.preview-stats {
  display: flex;
  gap: 20px;
}

.stat-box {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border-radius: 15px;
}

.stat-icon {
  font-size: 1.8rem;
}

.stat-text {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.stat-label {
  font-size: 0.8rem;
  color: #888;
}

.stat-value {
  font-size: 1.1rem;
  font-weight: bold;
  color: #333;
}

.adopt-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-top: auto;
}

.name-input {
  padding: 18px 24px;
  font-size: 1rem;
  border: 2px solid #e0e0e0;
  border-radius: 15px;
  outline: none;
  transition: all 0.3s ease;
}

.name-input:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.btn {
  padding: 18px 36px;
  font-size: 1rem;
  font-weight: bold;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-loading {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-right: 8px;
  vertical-align: middle;
}

.btn-adopt {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-size: 1.2rem;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.btn-adopt:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5);
}

.pet-section {
  max-width: 900px;
  margin: 0 auto;
}

.pet-main-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 30px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
  margin-bottom: 30px;
}

.pet-header-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #f0f0f0;
}

.pet-info-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.pet-avatar-badge {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.pet-icon {
  font-size: 1.8rem;
}

.pet-name-area {
  display: flex;
  align-items: center;
  gap: 12px;
}

.pet-name {
  font-size: 1.8rem;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.btn-rename {
  padding: 8px 16px;
  font-size: 0.85rem;
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-rename:hover {
  background: rgba(102, 126, 234, 0.2);
}

.pet-status-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  border-radius: 50px;
  font-weight: bold;
}

.pet-status-badge.full {
  background: linear-gradient(135deg, #a8e6cf 0%, #88d8b0 100%);
  color: #2d5a27;
}

.pet-status-badge.normal {
  background: linear-gradient(135deg, #89f7fe 0%, #66a6ff 100%);
  color: #1a4a7a;
}

.pet-status-badge.hungry {
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
  color: #7a3a1a;
}

.pet-status-badge.dead {
  background: linear-gradient(135deg, #e0e0e0 0%, #bdbdbd 100%);
  color: #424242;
}

.status-icon {
  font-size: 1.2rem;
}

.status-text {
  font-size: 0.95rem;
}

.hunger-section {
  margin-bottom: 35px;
}

.hunger-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 12px;
}

.hunger-label {
  font-weight: bold;
  color: #333;
  font-size: 1rem;
}

.hunger-value {
  font-size: 1.2rem;
  font-weight: bold;
  color: #667eea;
}

.hunger-progress {
  height: 28px;
  background: #f0f0f0;
  border-radius: 14px;
  overflow: hidden;
  box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.1);
}

.hunger-bar-fill {
  height: 100%;
  border-radius: 14px;
  transition: width 0.5s ease;
  position: relative;
}

.hunger-bar-fill.full {
  background: linear-gradient(90deg, #a8e6cf, #88d8b0);
}

.hunger-bar-fill.normal {
  background: linear-gradient(90deg, #89f7fe, #66a6ff);
}

.hunger-bar-fill.hungry {
  background: linear-gradient(90deg, #ffecd2, #fcb69f);
  animation: pulse 1.5s ease-in-out infinite;
}

.hunger-bar-fill.dead {
  background: linear-gradient(90deg, #e0e0e0, #bdbdbd);
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.hunger-bar-glow {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  width: 30%;
  background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.4), transparent);
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(200%); }
}

.hunger-hint {
  margin-top: 10px;
  font-size: 0.9rem;
}

.hint-hungry {
  color: #ff6b6b;
  font-weight: bold;
}

.hint-full {
  color: #2d8a2a;
  font-weight: bold;
}

.hint-dead {
  color: #757575;
  font-weight: bold;
}

.hint-normal {
  color: #888;
}

.pet-display-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 30px;
}

.pet-image-container {
  cursor: pointer;
  user-select: none;
  transition: transform 0.3s ease;
}

.pet-image-container:hover {
  transform: scale(1.02);
}

.pet-image-frame {
  position: relative;
  width: 350px;
  height: 350px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.25);
  border: 6px solid white;
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
}

.pet-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.pet-image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.overlay-full {
  background: linear-gradient(to top, rgba(168, 230, 207, 0.2), transparent 60%);
}

.overlay-hungry {
  background: linear-gradient(to top, rgba(252, 182, 159, 0.2), transparent 60%);
}

.overlay-dead {
  background: linear-gradient(to top, rgba(189, 189, 189, 0.3), transparent 60%);
}

.speech-bubble {
  position: absolute;
  top: 20px;
  right: -20px;
  background: white;
  padding: 12px 20px;
  border-radius: 20px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
  animation: bubble-pop 0.3s ease-out;
  z-index: 10;
}

.bubble-text {
  font-weight: bold;
  color: #333;
  font-size: 1rem;
}

@keyframes bubble-pop {
  0% { transform: scale(0); opacity: 0; }
  50% { transform: scale(1.1); }
  100% { transform: scale(1); opacity: 1; }
}

.love-bubbles {
  position: absolute;
  top: 10px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 15px;
  z-index: 10;
}

.bubble-heart {
  font-size: 1.8rem;
  animation: heart-up 1.8s ease-out forwards;
}

.bubble-heart.h1 { animation-delay: 0s; }
.bubble-heart.h2 { animation-delay: 0.2s; }
.bubble-heart.h3 { animation-delay: 0.4s; }

@keyframes heart-up {
  0% { 
    transform: translateY(0) scale(1) rotate(0deg); 
    opacity: 1; 
  }
  100% { 
    transform: translateY(-80px) scale(1.5) rotate(15deg); 
    opacity: 0; 
  }
}

.status-indicators {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 10px;
  z-index: 5;
}

.status-tag {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: bold;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.sleep-tag {
  background: linear-gradient(135deg, #e0f7fa 0%, #b2ebf2 100%);
  color: #00695c;
}

.hungry-tag {
  background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
  color: #c62828;
}

.dead-tag {
  background: linear-gradient(135deg, #f5f5f5 0%, #e0e0e0 100%);
  color: #424242;
}

.happy-tag {
  background: linear-gradient(135deg, #fce4ec 0%, #f8bbd9 100%);
  color: #c2185b;
}

.tag-icon {
  font-size: 1rem;
}

.action-buttons {
  display: flex;
  gap: 20px;
}

.btn-feed {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 20px 50px;
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
  color: #5d4037;
  box-shadow: 0 4px 15px rgba(252, 182, 159, 0.4);
}

.btn-feed:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(252, 182, 159, 0.5);
}

.btn-icon {
  font-size: 1.5rem;
}

.btn-text {
  font-size: 1.1rem;
  font-weight: bold;
}

.btn-subtitle {
  font-size: 0.8rem;
  opacity: 0.8;
}

.btn-revive {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 20px 50px;
  background: linear-gradient(135deg, #e0e0e0 0%, #bdbdbd 100%);
  color: #424242;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
}

.btn-revive:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
}

.animate-happy {
  animation: happy-bounce 0.5s ease-in-out;
}

.animate-hungry {
  animation: hungry-shake 0.5s ease-in-out;
}

.animate-idle {
  animation: wiggle 0.5s ease-in-out;
}

@keyframes happy-bounce {
  0%, 100% { transform: scale(1) rotate(0deg); }
  25% { transform: scale(1.05) rotate(-3deg); }
  75% { transform: scale(1.05) rotate(3deg); }
}

@keyframes hungry-shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-5px); }
  75% { transform: translateX(5px); }
}

@keyframes wiggle {
  0%, 100% { transform: rotate(0deg); }
  50% { transform: rotate(2deg); }
}

.status-full .pet-image-frame {
  border-color: #a8e6cf;
}

.status-hungry .pet-image-frame {
  border-color: #fcb69f;
  animation: hungry-glow 2s ease-in-out infinite;
}

@keyframes hungry-glow {
  0%, 100% { box-shadow: 0 15px 50px rgba(252, 182, 159, 0.3); }
  50% { box-shadow: 0 15px 50px rgba(252, 182, 159, 0.6); }
}

.status-dead .pet-image-frame {
  border-color: #bdbdbd;
  filter: grayscale(50%);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.heart-fade-enter-active {
  transition: opacity 0.1s ease;
}

.heart-fade-leave-active {
  transition: opacity 0.5s ease 1.3s;
}

.heart-fade-enter-from,
.heart-fade-leave-to {
  opacity: 0;
}

.tips-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 30px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
}

.tips-title {
  font-size: 1.3rem;
  font-weight: bold;
  color: #333;
  margin: 0 0 25px 0;
}

.tips-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.tip-card {
  display: flex;
  gap: 15px;
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border-radius: 15px;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.tip-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}

.tip-icon-box {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 1.5rem;
}

.tip-content {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.tip-title {
  font-weight: bold;
  color: #333;
}

.tip-desc {
  font-size: 0.9rem;
  color: #666;
  line-height: 1.5;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal-card {
  background: white;
  border-radius: 20px;
  padding: 30px;
  width: 100%;
  max-width: 400px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-title {
  font-size: 1.3rem;
  font-weight: bold;
  color: #333;
  margin: 0 0 20px 0;
  text-align: center;
}

.modal-input {
  width: 100%;
  padding: 16px 20px;
  font-size: 1rem;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  outline: none;
  transition: all 0.3s ease;
  box-sizing: border-box;
  margin-bottom: 20px;
}

.modal-input:focus {
  border-color: #667eea;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.btn-modal {
  padding: 12px 24px;
  font-size: 0.95rem;
  font-weight: bold;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-modal:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-cancel {
  background: #f0f0f0;
  color: #666;
}

.btn-cancel:hover {
  background: #e0e0e0;
}

.btn-confirm {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-confirm:hover:not(:disabled) {
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

@media (max-width: 768px) {
  .virtual-pet-page {
    padding: 20px 15px;
  }
  
  .page-title {
    font-size: 1.8rem;
  }
  
  .pet-preview-card {
    flex-direction: column;
  }
  
  .preview-image-container {
    padding: 30px;
    min-height: 250px;
  }
  
  .preview-cat {
    width: 200px;
    height: 200px;
  }
  
  .preview-info {
    padding: 30px 25px;
  }
  
  .preview-stats {
    flex-direction: column;
    gap: 10px;
  }
  
  .pet-main-card {
    padding: 25px 20px;
  }
  
  .pet-header-bar {
    flex-direction: column;
    gap: 20px;
    align-items: flex-start;
  }
  
  .pet-image-frame {
    width: 280px;
    height: 280px;
  }
  
  .tips-grid {
    grid-template-columns: 1fr;
  }
  
  .action-buttons {
    flex-direction: column;
    width: 100%;
  }
  
  .btn-feed,
  .btn-revive {
    width: 100%;
  }
}
</style>
