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
      <div class="pet-preview">
        <div class="pet-image-container">
          <div class="cat-preview idle-animation">
            <div class="css-cat css-cat-preview">
              <div class="cat-body">
                <div class="cat-ear cat-ear-left"></div>
                <div class="cat-ear cat-ear-right"></div>
                <div class="cat-face">
                  <div class="cat-eye cat-eye-left"></div>
                  <div class="cat-eye cat-eye-right"></div>
                  <div class="cat-nose"></div>
                  <div class="cat-mouth cat-mouth-happy"></div>
                </div>
                <div class="cat-whisker cat-whisker-left-top"></div>
                <div class="cat-whisker cat-whisker-left-middle"></div>
                <div class="cat-whisker cat-whisker-left-bottom"></div>
                <div class="cat-whisker cat-whisker-right-top"></div>
                <div class="cat-whisker cat-whisker-right-middle"></div>
                <div class="cat-whisker cat-whisker-right-bottom"></div>
              </div>
              <div class="cat-tail"></div>
            </div>
          </div>
        </div>
        <div class="pet-info-preview">
          <h2 class="pet-name-preview">一只可爱的小橘猫</h2>
          <p class="pet-desc">
            这是一只可爱的小橘猫，它会每天陪伴着你。<br />
            记得每天给它喂食哦，不然它会饿坏的！
          </p>
          <div class="pet-stats-preview">
            <div class="stat-item">
              <span class="stat-label">初始饱食度</span>
              <span class="stat-value">80/100</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">每分钟下降</span>
              <span class="stat-value">1 点</span>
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
              <span v-if="adopting">领养中...</span>
              <span v-else>🎉 领养它！</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="pet-section">
      <div class="pet-main">
        <div class="pet-header">
          <div class="pet-name-section">
            <h2 class="pet-name">{{ pet.name }}</h2>
            <button class="btn-rename" @click="showRenameModal = true">✏️ 改名</button>
          </div>
          <div class="pet-status" :class="pet.hunger_status">
            <span class="status-badge">{{ getStatusText(pet.hunger_status) }}</span>
          </div>
        </div>

        <div class="hunger-bar-section">
          <div class="hunger-label">
            <span>饱食度</span>
            <span class="hunger-value">{{ currentHunger }}/100</span>
          </div>
          <div class="hunger-bar">
            <div 
              class="hunger-fill" 
              :class="pet.hunger_status"
              :style="{ width: `${currentHunger}%` }"
            ></div>
          </div>
          <div class="hunger-hint">
            <span v-if="pet.hunger_status === 'hungry'" class="hint-warning">
              ⚠️ 宠物很饿了，快喂食！
            </span>
            <span v-else-if="pet.hunger_status === 'full'" class="hint-good">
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

        <div class="pet-display-area">
          <div 
            class="pet-container" 
            :class="petAnimationClass"
            @click="handlePetClick"
          >
            <div class="pet-image-wrapper" :class="`pet-status-${pet.hunger_status}`">
              <div class="css-cat" :class="`cat-${pet.hunger_status} ${isPetting ? 'cat-happy' : ''}`">
                <div class="cat-body">
                  <div class="cat-ear cat-ear-left"></div>
                  <div class="cat-ear cat-ear-right"></div>
                  <div class="cat-face">
                    <div v-if="pet.is_dead" class="cat-dead-eye cat-eye-left">✖</div>
                    <div v-else class="cat-eye cat-eye-left"></div>
                    <div v-if="pet.is_dead" class="cat-dead-eye cat-eye-right">✖</div>
                    <div v-else class="cat-eye cat-eye-right"></div>
                    <div class="cat-nose"></div>
                    <div v-if="pet.hunger_status === 'hungry' && !pet.is_dead" class="cat-mouth cat-mouth-sad"></div>
                    <div v-else-if="pet.hunger_status === 'full' && !pet.is_dead" class="cat-mouth cat-mouth-happy"></div>
                    <div v-else-if="pet.is_dead" class="cat-mouth cat-mouth-sad"></div>
                    <div v-else class="cat-mouth cat-mouth-normal"></div>
                    <div v-if="isPetting" class="cat-blush cat-blush-left"></div>
                    <div v-if="isPetting" class="cat-blush cat-blush-right"></div>
                  </div>
                  <div class="cat-whisker cat-whisker-left-top"></div>
                  <div class="cat-whisker cat-whisker-left-middle"></div>
                  <div class="cat-whisker cat-whisker-left-bottom"></div>
                  <div class="cat-whisker cat-whisker-right-top"></div>
                  <div class="cat-whisker cat-whisker-right-middle"></div>
                  <div class="cat-whisker cat-whisker-right-bottom"></div>
                </div>
                <div class="cat-tail"></div>
                
                <div v-if="pet.hunger_status === 'full' && !pet.is_dead" class="cat-zzz">
                  <span class="zzz zzz-1">Z</span>
                  <span class="zzz zzz-2">z</span>
                  <span class="zzz zzz-3">z</span>
                </div>
                <div v-if="pet.hunger_status === 'hungry' && !pet.is_dead" class="cat-hungry-bubble">
                  💔
                </div>
              </div>
              
              <div v-if="showMeowBubble" class="speech-bubble meow">
                喵~
              </div>
              
              <div v-if="showLoveEffect" class="love-effect">
                <span class="heart">❤️</span>
                <span class="heart">💕</span>
                <span class="heart">💖</span>
              </div>
            </div>
          </div>

          <div class="pet-actions">
            <button 
              v-if="!pet.is_dead"
              class="btn btn-feed" 
              @click="handleFeed"
              :disabled="feeding || !pet.can_feed"
            >
              <span>🍖 喂食</span>
              <span class="food-cost">(消耗1份猫粮)</span>
            </button>
            
            <button 
              v-if="pet.is_dead"
              class="btn btn-revive" 
              @click="handleRevive"
              :disabled="reviving"
            >
              <span v-if="reviving">处理中...</span>
              <span v-else>🔄 重新领养</span>
            </button>
          </div>
        </div>
      </div>

      <div class="pet-tips">
        <h3 class="tips-title">📖 饲养指南</h3>
        <div class="tips-grid">
          <div class="tip-item">
            <div class="tip-icon">🍗</div>
            <div class="tip-content">
              <div class="tip-title">喂食</div>
              <div class="tip-desc">点击喂食按钮，每次消耗1份猫粮，增加20点饱食度</div>
            </div>
          </div>
          <div class="tip-item">
            <div class="tip-icon">⏱️</div>
            <div class="tip-content">
              <div class="tip-title">饱食度</div>
              <div class="tip-desc">每分钟自动下降1点，0点时宠物会饿死</div>
            </div>
          </div>
          <div class="tip-item">
            <div class="tip-icon">💕</div>
            <div class="tip-content">
              <div class="tip-title">互动</div>
              <div class="tip-desc">饱腹状态下点击宠物，它会开心地撒娇</div>
            </div>
          </div>
          <div class="tip-item">
            <div class="tip-icon">🛒</div>
            <div class="tip-content">
              <div class="tip-title">猫粮</div>
              <div class="tip-desc">去商城购买虚拟猫粮（暂免费提供）</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showRenameModal" class="modal-overlay" @click.self="showRenameModal = false">
      <div class="modal-content">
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
          <button class="btn btn-cancel" @click="showRenameModal = false">取消</button>
          <button class="btn btn-confirm" @click="handleRename" :disabled="renaming">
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

const petAnimationClass = ref('normal-state')
const showMeowBubble = ref(false)
const showLoveEffect = ref(false)
const isPetting = ref(false)

let hungerTimer: number | null = null
let meowTimer: number | null = null

const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    full: '😋 饱腹',
    normal: '😊 正常',
    hungry: '😿 饥饿',
    dead: '💀 饿死'
  }
  return statusMap[status] || '未知'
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
    petAnimationClass.value = 'happy-state'
    isPetting.value = true
    setTimeout(() => {
      petAnimationClass.value = 'normal-state'
      isPetting.value = false
    }, 2000)
  } else if (pet.value.hunger_status === 'hungry') {
    triggerMeow()
  } else {
    triggerMeow()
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

onMounted(() => {
  fetchPet()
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
  background: linear-gradient(135deg, #fffaf0 0%, #ffe4e1 50%, #e6f7ff 100%);
  padding: 40px 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 2.5rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 10px 0;
}

.page-subtitle {
  font-size: 1.1rem;
  color: #8b7355;
  margin: 0;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 15px;
  color: #999;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f0f0f0;
  border-top-color: #add8e6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.adopt-section {
  max-width: 800px;
  margin: 0 auto;
}

.pet-preview {
  display: flex;
  background: white;
  border-radius: 30px;
  padding: 40px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
  border: 3px solid #ffdab9;
  gap: 40px;
}

.pet-image-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.cat-preview {
  width: 200px;
  height: 200px;
  border-radius: 50%;
  overflow: hidden;
  background: #fffaf0;
  border: 4px solid #ffdab9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.pet-info-preview {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.pet-name-preview {
  font-size: 1.8rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.pet-desc {
  font-size: 1rem;
  color: #8b7355;
  line-height: 1.8;
  margin: 0;
}

.pet-stats-preview {
  display: flex;
  gap: 30px;
  padding: 15px;
  background: #fffaf0;
  border-radius: 15px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.stat-label {
  font-size: 0.85rem;
  color: #999;
}

.stat-value {
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
}

.adopt-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-top: 10px;
}

.name-input {
  padding: 15px 20px;
  font-size: 1rem;
  border: 2px solid #d4c5b8;
  border-radius: 15px;
  outline: none;
  transition: border-color 0.3s ease;
}

.name-input:focus {
  border-color: #87ceeb;
}

.btn {
  padding: 15px 30px;
  font-size: 1rem;
  font-weight: bold;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-adopt {
  background: linear-gradient(135deg, #ff9a9e 0%, #fad0c4 100%);
  color: white;
  font-size: 1.2rem;
  box-shadow: 0 4px 15px rgba(255, 154, 158, 0.4);
}

.btn-adopt:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(255, 154, 158, 0.5);
}

.pet-section {
  max-width: 900px;
  margin: 0 auto;
}

.pet-main {
  background: white;
  border-radius: 30px;
  padding: 40px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
  border: 3px solid #ffdab9;
}

.pet-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.pet-name-section {
  display: flex;
  align-items: center;
  gap: 15px;
}

.pet-name {
  font-size: 2rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.btn-rename {
  padding: 8px 16px;
  font-size: 0.85rem;
  color: #87ceeb;
  background: transparent;
  border: 2px solid #87ceeb;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-rename:hover {
  background: #87ceeb;
  color: white;
}

.pet-status {
  display: flex;
  align-items: center;
}

.status-badge {
  padding: 8px 20px;
  border-radius: 20px;
  font-weight: bold;
  font-size: 0.95rem;
}

.pet-status.full .status-badge {
  background: linear-gradient(135deg, #a8e6cf 0%, #88d8b0 100%);
  color: white;
}

.pet-status.normal .status-badge {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: white;
}

.pet-status.hungry .status-badge {
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
  color: white;
}

.pet-status.dead .status-badge {
  background: linear-gradient(135deg, #d4d4d4 0%, #a8a8a8 100%);
  color: white;
}

.hunger-bar-section {
  margin-bottom: 30px;
}

.hunger-label {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  font-weight: 600;
  color: #5c3a21;
}

.hunger-value {
  font-size: 1.1rem;
  color: #87ceeb;
}

.hunger-bar {
  height: 24px;
  background: #f0f0f0;
  border-radius: 12px;
  overflow: hidden;
}

.hunger-fill {
  height: 100%;
  transition: width 0.5s ease;
  border-radius: 12px;
}

.hunger-fill.full {
  background: linear-gradient(90deg, #a8e6cf, #88d8b0);
}

.hunger-fill.normal {
  background: linear-gradient(90deg, #add8e6, #87ceeb);
}

.hunger-fill.hungry {
  background: linear-gradient(90deg, #ffecd2, #fcb69f);
}

.hunger-fill.dead {
  background: linear-gradient(90deg, #d4d4d4, #a8a8a8);
}

.hunger-hint {
  margin-top: 10px;
  font-size: 0.9rem;
}

.hint-warning {
  color: #ff6b6b;
  font-weight: bold;
}

.hint-good {
  color: #88d8b0;
  font-weight: bold;
}

.hint-dead {
  color: #999;
  font-weight: bold;
}

.hint-normal {
  color: #8b7355;
}

.pet-display-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 30px;
  padding: 30px 0;
}

.pet-container {
  position: relative;
  cursor: pointer;
  user-select: none;
}

.pet-image-wrapper {
  position: relative;
  width: 250px;
  height: 250px;
  border-radius: 50%;
  overflow: visible;
  background: #fffaf0;
  border: 5px solid #ffdab9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.normal-state .pet-image-wrapper {
  animation: idle-bounce 2s ease-in-out infinite;
}

.happy-state .pet-image-wrapper {
  animation: happy-bounce 0.5s ease-in-out;
}

.hungry-state .pet-image-wrapper {
  animation: hungry-shake 0.5s ease-in-out infinite;
}

@keyframes idle-bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}

@keyframes happy-bounce {
  0%, 100% { transform: scale(1) rotate(0); }
  25% { transform: scale(1.1) rotate(-5deg); }
  75% { transform: scale(1.1) rotate(5deg); }
}

@keyframes hungry-shake {
  0%, 100% { transform: rotate(-3deg); }
  50% { transform: rotate(3deg); }
}

.speech-bubble {
  position: absolute;
  top: -30px;
  right: -20px;
  background: white;
  padding: 8px 16px;
  border-radius: 15px;
  font-weight: bold;
  color: #5c3a21;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  animation: bubble-pop 0.3s ease-out;
  z-index: 10;
}

.speech-bubble::after {
  content: '';
  position: absolute;
  bottom: -8px;
  left: 20px;
  width: 0;
  height: 0;
  border-left: 8px solid transparent;
  border-right: 8px solid transparent;
  border-top: 8px solid white;
}

@keyframes bubble-pop {
  0% { transform: scale(0); opacity: 0; }
  100% { transform: scale(1); opacity: 1; }
}

.love-effect {
  position: absolute;
  top: -20px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 10px;
  z-index: 10;
}

.heart {
  font-size: 1.5rem;
  animation: heart-float 1.5s ease-out forwards;
}

.heart:nth-child(1) { animation-delay: 0s; }
.heart:nth-child(2) { animation-delay: 0.2s; }
.heart:nth-child(3) { animation-delay: 0.4s; }

@keyframes heart-float {
  0% { transform: translateY(0) scale(1); opacity: 1; }
  100% { transform: translateY(-50px) scale(1.5); opacity: 0; }
}

.pet-actions {
  display: flex;
  gap: 20px;
}

.btn-feed {
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
  color: #5c3a21;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 15px 40px;
  box-shadow: 0 4px 15px rgba(252, 182, 159, 0.3);
}

.btn-feed:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(252, 182, 159, 0.4);
}

.food-cost {
  font-size: 0.8rem;
  opacity: 0.8;
}

.btn-revive {
  background: linear-gradient(135deg, #d4d4d4 0%, #a8a8a8 100%);
  color: white;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.btn-revive:hover:not(:disabled) {
  transform: translateY(-2px);
}

.pet-tips {
  margin-top: 40px;
  background: white;
  border-radius: 30px;
  padding: 40px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
  border: 3px solid #ffdab9;
}

.tips-title {
  font-size: 1.3rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 25px 0;
}

.tips-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.tip-item {
  display: flex;
  gap: 15px;
  padding: 20px;
  background: #fffaf0;
  border-radius: 15px;
}

.tip-icon {
  font-size: 2rem;
}

.tip-content {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.tip-title {
  font-weight: bold;
  color: #5c3a21;
}

.tip-desc {
  font-size: 0.9rem;
  color: #8b7355;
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

.modal-content {
  background: white;
  border-radius: 20px;
  padding: 30px;
  width: 100%;
  max-width: 400px;
}

.modal-title {
  font-size: 1.3rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 20px 0;
  text-align: center;
}

.modal-input {
  width: 100%;
  padding: 15px 20px;
  font-size: 1rem;
  border: 2px solid #d4c5b8;
  border-radius: 15px;
  outline: none;
  transition: border-color 0.3s ease;
  box-sizing: border-box;
  margin-bottom: 20px;
}

.modal-input:focus {
  border-color: #87ceeb;
}

.modal-actions {
  display: flex;
  gap: 15px;
  justify-content: flex-end;
}

.btn-cancel {
  background: #f0f0f0;
  color: #666;
}

.btn-cancel:hover {
  background: #e0e0e0;
}

.btn-confirm {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
}

.btn-confirm:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 15px rgba(135, 206, 235, 0.3);
}

.idle-animation {
  animation: idle-bounce 2s ease-in-out infinite;
}

/* CSS Cat Styles */
.css-cat {
  position: relative;
  width: 120px;
  height: 120px;
}

.css-cat-preview {
  width: 150px;
  height: 150px;
}

.cat-body {
  position: absolute;
  width: 90px;
  height: 80px;
  background: linear-gradient(135deg, #ff9a56 0%, #ff7c48 100%);
  border-radius: 50% 50% 45% 45%;
  top: 30px;
  left: 15px;
  box-shadow: 0 4px 10px rgba(255, 124, 72, 0.3);
}

.cat-ear {
  position: absolute;
  width: 0;
  height: 0;
  border-left: 12px solid transparent;
  border-right: 12px solid transparent;
  border-bottom: 25px solid #ff9a56;
  top: 8px;
}

.cat-ear::after {
  content: '';
  position: absolute;
  width: 0;
  height: 0;
  border-left: 6px solid transparent;
  border-right: 6px solid transparent;
  border-bottom: 14px solid #ffcccc;
  top: 11px;
  left: -6px;
}

.cat-ear-left {
  left: 18px;
  transform: rotate(-15deg);
}

.cat-ear-right {
  right: 18px;
  transform: rotate(15deg);
}

.cat-face {
  position: absolute;
  width: 70px;
  height: 50px;
  top: 40px;
  left: 25px;
}

.cat-eye {
  position: absolute;
  width: 14px;
  height: 16px;
  background: #333;
  border-radius: 50%;
  top: 5px;
  animation: blink 4s ease-in-out infinite;
}

.cat-eye::before {
  content: '';
  position: absolute;
  width: 5px;
  height: 5px;
  background: white;
  border-radius: 50%;
  top: 3px;
  right: 2px;
}

.cat-eye-left {
  left: 10px;
}

.cat-eye-right {
  right: 10px;
}

@keyframes blink {
  0%, 96%, 100% { transform: scaleY(1); }
  98% { transform: scaleY(0.1); }
}

.cat-dead-eye {
  position: absolute;
  width: 14px;
  height: 14px;
  top: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: bold;
  color: #666;
}

.cat-dead-eye.cat-eye-left {
  left: 10px;
}

.cat-dead-eye.cat-eye-right {
  right: 10px;
}

.cat-nose {
  position: absolute;
  width: 12px;
  height: 10px;
  background: #ff8fab;
  border-radius: 50% 50% 50% 50%;
  top: 25px;
  left: 29px;
}

.cat-mouth {
  position: absolute;
  top: 32px;
  left: 25px;
  width: 20px;
  height: 12px;
}

.cat-mouth-normal {
  border-bottom: 3px solid #666;
  border-radius: 0 0 10px 10px;
}

.cat-mouth-happy {
  border-bottom: 3px solid #666;
  border-radius: 0 0 15px 15px;
  height: 15px;
}

.cat-mouth-sad {
  border-top: 3px solid #666;
  border-radius: 10px 10px 0 0;
  top: 38px;
  height: 0;
}

.cat-blush {
  position: absolute;
  width: 18px;
  height: 10px;
  background: rgba(255, 143, 171, 0.5);
  border-radius: 50%;
  top: 20px;
}

.cat-blush-left {
  left: 0;
}

.cat-blush-right {
  right: 0;
}

.cat-whisker {
  position: absolute;
  width: 25px;
  height: 2px;
  background: #cc8866;
}

.cat-whisker-left-top {
  top: 20px;
  left: -15px;
  transform: rotate(-10deg);
}

.cat-whisker-left-middle {
  top: 28px;
  left: -18px;
  transform: rotate(0deg);
}

.cat-whisker-left-bottom {
  top: 36px;
  left: -15px;
  transform: rotate(10deg);
}

.cat-whisker-right-top {
  top: 20px;
  right: -15px;
  transform: rotate(10deg);
}

.cat-whisker-right-middle {
  top: 28px;
  right: -18px;
  transform: rotate(0deg);
}

.cat-whisker-right-bottom {
  top: 36px;
  right: -15px;
  transform: rotate(-10deg);
}

.cat-tail {
  position: absolute;
  width: 12px;
  height: 50px;
  background: linear-gradient(to top, #ff9a56, #ff7c48);
  border-radius: 50% 50% 30% 30%;
  bottom: 5px;
  right: 0;
  transform-origin: bottom center;
  transform: rotate(25deg);
  animation: tail-wag 1.5s ease-in-out infinite;
}

@keyframes tail-wag {
  0%, 100% { transform: rotate(25deg); }
  50% { transform: rotate(35deg); }
}

/* Sleeping cat (full) */
.cat-full .cat-eye {
  background: transparent;
  border-top: 3px solid #666;
  border-radius: 0;
  height: 0;
  top: 12px;
  animation: none;
}

.cat-full .cat-eye::before {
  display: none;
}

.cat-zzz {
  position: absolute;
  top: -10px;
  right: 0;
  z-index: 5;
}

.zzz {
  position: absolute;
  color: #87ceeb;
  font-weight: bold;
  animation: zzz-float 2s ease-in-out infinite;
}

.zzz-1 {
  top: 0;
  right: 0;
  font-size: 14px;
  animation-delay: 0s;
}

.zzz-2 {
  top: -15px;
  right: 15px;
  font-size: 12px;
  animation-delay: 0.3s;
}

.zzz-3 {
  top: -25px;
  right: 30px;
  font-size: 10px;
  animation-delay: 0.6s;
}

@keyframes zzz-float {
  0%, 100% { transform: translateY(0); opacity: 1; }
  50% { transform: translateY(-5px); opacity: 0.7; }
}

/* Hungry cat */
.cat-hungry .cat-eye {
  width: 16px;
  height: 18px;
}

.cat-hungry .cat-body {
  animation: hungry-body 1s ease-in-out infinite;
}

@keyframes hungry-body {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(0.98); }
}

.cat-hungry-bubble {
  position: absolute;
  top: -5px;
  right: -10px;
  font-size: 20px;
  animation: broken-heart 1.5s ease-in-out infinite;
}

@keyframes broken-heart {
  0%, 100% { transform: scale(1) rotate(0deg); opacity: 1; }
  50% { transform: scale(1.1) rotate(10deg); opacity: 0.7; }
}

/* Dead cat */
.cat-dead .cat-body {
  background: linear-gradient(135deg, #d4d4d4 0%, #b8b8b8 100%);
  opacity: 0.8;
}

.cat-dead .cat-ear {
  border-bottom-color: #d4d4d4;
}

.cat-dead .cat-ear::after {
  border-bottom-color: #e8e8e8;
}

.cat-dead .cat-tail {
  background: linear-gradient(to top, #d4d4d4, #b8b8b8);
  animation: none;
  transform: rotate(45deg);
}

/* Happy cat (petting) */
.cat-happy .cat-body {
  background: linear-gradient(135deg, #ffb380 0%, #ff9a66 100%);
  animation: purr 0.3s ease-in-out infinite alternate;
}

@keyframes purr {
  0% { transform: scale(1) rotate(-2deg); }
  100% { transform: scale(1.02) rotate(2deg); }
}

.cat-happy .cat-tail {
  animation: tail-frenzy 0.3s ease-in-out infinite;
}

@keyframes tail-frenzy {
  0% { transform: rotate(15deg); }
  100% { transform: rotate(45deg); }
}

@media (max-width: 768px) {
  .virtual-pet-page {
    padding: 20px 15px;
  }
  
  .page-title {
    font-size: 1.8rem;
  }
  
  .pet-preview {
    flex-direction: column;
    padding: 30px 20px;
  }
  
  .pet-stats-preview {
    flex-direction: column;
    gap: 10px;
  }
  
  .pet-main {
    padding: 30px 20px;
  }
  
  .pet-header {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .tips-grid {
    grid-template-columns: 1fr;
  }
  
  .pet-image-wrapper {
    width: 200px;
    height: 200px;
  }
}
</style>
