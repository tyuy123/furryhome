<template>
  <div class="profile-page">
    <div class="profile-container">
      <div class="profile-header">
        <div class="avatar-section">
          <div class="avatar-wrapper">
            <img 
              v-if="userStore.avatar" 
              :src="getImageUrl(userStore.avatar)" 
              :alt="userStore.nickname" 
              class="avatar-img" 
            />
            <div class="avatar-placeholder" v-else>
              <span class="avatar-text">{{ getInitial() }}</span>
            </div>
            <div class="avatar-overlay" @click="triggerAvatarUpload">
              <span class="camera-icon">📷</span>
              <span class="change-text">更换头像</span>
            </div>
          </div>
          <input 
            type="file" 
            ref="avatarInputRef" 
            accept="image/*" 
            @change="handleAvatarChange" 
            style="display: none;" 
          />
        </div>
        
        <div class="user-info-section">
          <h1 class="user-name">{{ userStore.nickname || userStore.username }}</h1>
          <p class="user-tagline" v-if="userStore.userInfo?.tagline">「{{ userStore.userInfo?.tagline }}」</p>
          <p class="user-bio" v-if="userStore.userInfo?.bio">{{ userStore.userInfo?.bio }}</p>
          <div class="user-stats">
            <div class="stat-item">
              <span class="stat-value">{{ pets.length + videos.length }}</span>
              <span class="stat-label">发布内容</span>
            </div>
            <div class="stat-item" @click="goOrders">
              <span class="stat-value">{{ orderCount }}</span>
              <span class="stat-label">我的订单</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="profile-content">
        <div class="tab-nav">
          <div 
            class="tab-item" 
            :class="{ active: activeTab === 'edit' }"
            @click="activeTab = 'edit'"
          >
            <span class="tab-icon">✏️</span>
            <span class="tab-text">编辑资料</span>
          </div>
          <div 
            class="tab-item" 
            :class="{ active: activeTab === 'pets' }"
            @click="activeTab = 'pets'"
          >
            <span class="tab-icon">🐾</span>
            <span class="tab-text">我的宠物</span>
            <span class="tab-count" v-if="pets.length > 0">{{ pets.length }}</span>
          </div>
          <div 
            class="tab-item" 
            :class="{ active: activeTab === 'videos' }"
            @click="activeTab = 'videos'"
          >
            <span class="tab-icon">🎬</span>
            <span class="tab-text">我的视频</span>
            <span class="tab-count" v-if="videos.length > 0">{{ videos.length }}</span>
          </div>
        </div>
        
        <div class="tab-content">
          <div v-if="activeTab === 'edit'" class="edit-tab">
            <div class="edit-form">
              <div class="form-row">
                <div class="form-group">
                  <label class="form-label">用户名</label>
                  <input 
                    type="text" 
                    :value="userStore.username" 
                    class="form-input"
                    disabled
                    title="用户名不可修改"
                  />
                  <span class="form-hint">用户名注册后不可修改</span>
                </div>
                <div class="form-group">
                  <label class="form-label">昵称</label>
                  <input 
                    type="text" 
                    v-model="editForm.nickname" 
                    class="form-input"
                    placeholder="请输入昵称"
                  />
                </div>
              </div>
              
              <div class="form-row">
                <div class="form-group">
                  <label class="form-label">邮箱</label>
                  <input 
                    type="email" 
                    v-model="editForm.email" 
                    class="form-input"
                    placeholder="请输入邮箱"
                  />
                </div>
                <div class="form-group">
                  <label class="form-label">手机号</label>
                  <input 
                    type="tel" 
                    v-model="editForm.phone" 
                    class="form-input"
                    placeholder="请输入手机号"
                  />
                </div>
              </div>
              
              <div class="form-group">
                <label class="form-label">一句话宣传语</label>
                <input 
                  type="text" 
                  v-model="editForm.tagline" 
                  class="form-input"
                  placeholder="一句话介绍自己，不超过100字"
                  maxlength="100"
                />
              </div>
              
              <div class="form-group">
                <label class="form-label">个人简介</label>
                <textarea 
                  v-model="editForm.bio" 
                  class="form-textarea"
                  placeholder="详细介绍一下你自己和你的宠物..."
                  rows="4"
                ></textarea>
              </div>
              
              <div class="form-divider"></div>
              
              <div class="form-section-title">📫 收货地址</div>
              
              <div class="form-row">
                <div class="form-group">
                  <label class="form-label">省份</label>
                  <input 
                    type="text" 
                    v-model="editForm.province" 
                    class="form-input"
                    placeholder="如：北京市"
                  />
                </div>
                <div class="form-group">
                  <label class="form-label">城市</label>
                  <input 
                    type="text" 
                    v-model="editForm.city" 
                    class="form-input"
                    placeholder="如：北京市"
                  />
                </div>
                <div class="form-group">
                  <label class="form-label">区县</label>
                  <input 
                    type="text" 
                    v-model="editForm.district" 
                    class="form-input"
                    placeholder="如：朝阳区"
                  />
                </div>
              </div>
              
              <div class="form-group">
                <label class="form-label">详细地址</label>
                <input 
                  type="text" 
                  v-model="editForm.address" 
                  class="form-input"
                  placeholder="请输入详细地址"
                />
              </div>
              
              <div class="form-actions">
                <button class="btn btn-cancel" @click="resetForm">取消</button>
                <button class="btn btn-save" @click="saveProfile" :disabled="saving">
                  <span v-if="saving">保存中...</span>
                  <span v-else>保存修改</span>
                </button>
              </div>
            </div>
          </div>
          
          <div v-else-if="activeTab === 'pets'" class="pets-tab">
            <div v-if="loadingPets" class="loading-container">
              <div class="loading-spinner"></div>
              <span>加载中...</span>
            </div>
            
            <div v-else-if="pets.length === 0" class="empty-section">
              <div class="empty-icon">🐱</div>
              <p class="empty-text">还没有上传宠物照片</p>
              <button class="btn btn-primary" @click="goHome">
                <span>📸</span> 去上传宠物照片
              </button>
            </div>
            
            <div v-else class="pets-grid">
              <PetCard 
                v-for="pet in pets" 
                :key="pet.id" 
                :pet="pet" 
                @view-detail="goPetDetail"
              />
            </div>
          </div>
          
          <div v-else-if="activeTab === 'videos'" class="videos-tab">
            <div v-if="loadingVideos" class="loading-container">
              <div class="loading-spinner"></div>
              <span>加载中...</span>
            </div>
            
            <div v-else-if="videos.length === 0" class="empty-section">
              <div class="empty-icon">🎬</div>
              <p class="empty-text">还没有上传宠物视频</p>
              <button class="btn btn-primary" @click="goVideoUpload">
                <span>📤</span> 去上传宠物视频
              </button>
            </div>
            
            <div v-else class="videos-grid">
              <VideoCard 
                v-for="video in videos" 
                :key="video.id" 
                :video="video" 
                @view-detail="goVideoDetail"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import PetCard from '@/components/PetCard.vue'
import VideoCard from '@/components/VideoCard.vue'
import { updateProfile, getMyPets, getMyVideos } from '@/api/auth'
import { getImageUrl } from '@/utils'
import type { UserUpdateParams, Pet, Video } from '@/types'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref<'edit' | 'pets' | 'videos'>('edit')
const saving = ref(false)
const loadingPets = ref(false)
const loadingVideos = ref(false)
const pets = ref<Pet[]>([])
const videos = ref<Video[]>([])
const orderCount = ref(0)
const avatarInputRef = ref<HTMLInputElement | null>(null)

const editForm = reactive<UserUpdateParams>({
  nickname: '',
  email: '',
  phone: '',
  bio: '',
  tagline: '',
  province: '',
  city: '',
  district: '',
  address: ''
})

const getInitial = () => {
  const name = userStore.nickname || userStore.username
  return name ? name.charAt(0).toUpperCase() : 'U'
}

const triggerAvatarUpload = () => {
  avatarInputRef.value?.click()
}

const handleAvatarChange = async (e: Event) => {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  
  alert('头像上传功能需要后端配合上传图片，然后更新用户资料。请先保存其他修改。')
  input.value = ''
}

const resetForm = () => {
  const user = userStore.userInfo
  editForm.nickname = user?.nickname || ''
  editForm.email = user?.email || ''
  editForm.phone = user?.phone || ''
  editForm.bio = user?.bio || ''
  editForm.tagline = user?.tagline || ''
  editForm.province = user?.province || ''
  editForm.city = user?.city || ''
  editForm.district = user?.district || ''
  editForm.address = user?.address || ''
}

const saveProfile = async () => {
  saving.value = true
  try {
    const updateData: UserUpdateParams = {}
    if (editForm.nickname) updateData.nickname = editForm.nickname
    if (editForm.email) updateData.email = editForm.email
    if (editForm.phone) updateData.phone = editForm.phone
    if (editForm.bio) updateData.bio = editForm.bio
    if (editForm.tagline) updateData.tagline = editForm.tagline
    if (editForm.province) updateData.province = editForm.province
    if (editForm.city) updateData.city = editForm.city
    if (editForm.district) updateData.district = editForm.district
    if (editForm.address) updateData.address = editForm.address
    
    const result = await updateProfile(updateData)
    userStore.setUserInfo(result)
    alert('资料保存成功！')
  } catch (error) {
    console.error('Failed to save profile:', error)
    alert('保存失败，请稍后重试')
  } finally {
    saving.value = false
  }
}

const fetchMyPets = async () => {
  loadingPets.value = true
  try {
    const data = await getMyPets({ limit: 50 })
    pets.value = (data as unknown as Pet[]) || []
  } catch (error) {
    console.error('Failed to fetch pets:', error)
    pets.value = []
  } finally {
    loadingPets.value = false
  }
}

const fetchMyVideos = async () => {
  loadingVideos.value = true
  try {
    const data = await getMyVideos({ limit: 50 })
    videos.value = (data as unknown as Video[]) || []
  } catch (error) {
    console.error('Failed to fetch videos:', error)
    videos.value = []
  } finally {
    loadingVideos.value = false
  }
}

const goPetDetail = (petId: number) => {
  router.push(`/pets/${petId}`)
}

const goVideoDetail = (videoId: number) => {
  router.push(`/videos/${videoId}`)
}

const goVideoUpload = () => {
  router.push('/video-upload')
}

const goOrders = () => {
  router.push('/orders')
}

const goHome = () => {
  router.push('/')
}

watch(() => activeTab.value, (newTab) => {
  if (newTab === 'pets' && pets.value.length === 0) {
    fetchMyPets()
  } else if (newTab === 'videos' && videos.value.length === 0) {
    fetchMyVideos()
  }
})

onMounted(() => {
  resetForm()
})
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fffaf0 0%, #fff8e6 50%, #ffe4b5 100%);
  padding: 30px;
}

.profile-container {
  max-width: 1000px;
  margin: 0 auto;
}

.profile-header {
  display: flex;
  gap: 40px;
  background: white;
  border-radius: 20px;
  padding: 40px;
  margin-bottom: 30px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 3px solid #f5deb3;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.avatar-wrapper {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  overflow: hidden;
  border: 4px solid #ffdab9;
  cursor: pointer;
  transition: all 0.3s ease;
}

.avatar-wrapper:hover {
  border-color: #87ceeb;
  transform: scale(1.05);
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
  font-size: 2.5rem;
  font-weight: bold;
  color: #5c3a21;
}

.avatar-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.avatar-wrapper:hover .avatar-overlay {
  opacity: 1;
}

.camera-icon {
  font-size: 1.5rem;
}

.change-text {
  font-size: 0.75rem;
  color: white;
}

.user-info-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.user-name {
  font-size: 2rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.user-tagline {
  font-size: 1rem;
  color: #87ceeb;
  font-style: italic;
  margin: 0;
}

.user-bio {
  font-size: 0.95rem;
  color: #8b7355;
  margin: 0;
  line-height: 1.6;
}

.user-stats {
  display: flex;
  gap: 30px;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px dashed #f5deb3;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.stat-item:hover {
  transform: translateY(-2px);
}

.stat-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #5c3a21;
}

.stat-label {
  font-size: 0.85rem;
  color: #8b7355;
}

.profile-content {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 3px solid #f5deb3;
}

.tab-nav {
  display: flex;
  border-bottom: 2px solid #f5deb3;
  background: #fffaf0;
}

.tab-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 15px 30px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  border-bottom: 3px solid transparent;
}

.tab-item:hover {
  background: #ffe4b5;
}

.tab-item.active {
  background: white;
  border-bottom-color: #87ceeb;
}

.tab-icon {
  font-size: 1.2rem;
}

.tab-text {
  font-size: 1rem;
  font-weight: 600;
  color: #5c3a21;
}

.tab-count {
  background: #ff6b6b;
  color: white;
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: bold;
}

.tab-content {
  padding: 30px;
}

.edit-tab {
  max-width: 600px;
}

.edit-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-size: 0.95rem;
  font-weight: 600;
  color: #5c3a21;
}

.form-input {
  padding: 12px 16px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 12px;
  background: white;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  font-family: inherit;
}

.form-input:focus {
  border-color: #87ceeb;
  box-shadow: 0 0 0 3px rgba(135, 206, 235, 0.3);
}

.form-input:disabled {
  background: #f5f5f5;
  cursor: not-allowed;
  color: #999;
}

.form-hint {
  font-size: 0.8rem;
  color: #999;
}

.form-textarea {
  padding: 12px 16px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 12px;
  background: white;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  font-family: inherit;
  resize: vertical;
}

.form-textarea:focus {
  border-color: #87ceeb;
  box-shadow: 0 0 0 3px rgba(135, 206, 235, 0.3);
}

.form-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, #f5deb3, transparent);
  margin: 10px 0;
}

.form-section-title {
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
  margin-bottom: 5px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #f5deb3;
}

.btn {
  padding: 12px 30px;
  font-size: 1rem;
  font-weight: bold;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-family: inherit;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-cancel {
  background: #f5f5f5;
  color: #666;
}

.btn-cancel:hover:not(:disabled) {
  background: #e0e0e0;
}

.btn-save {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
}

.btn-save:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
}

.btn-primary {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
}

.loading-container,
.empty-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 15px;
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
  to {
    transform: rotate(360deg);
  }
}

.empty-icon {
  font-size: 4rem;
}

.empty-text {
  font-size: 1.1rem;
  color: #8b7355;
  margin: 0;
}

.pets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 25px;
}

.videos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 25px;
}

@media (max-width: 768px) {
  .profile-page {
    padding: 15px;
  }
  
  .profile-header {
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 30px 20px;
  }
  
  .user-stats {
    justify-content: center;
  }
  
  .tab-nav {
    flex-wrap: wrap;
  }
  
  .tab-item {
    flex: 1;
    justify-content: center;
    padding: 12px 15px;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .pets-grid,
  .videos-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }
}
</style>
