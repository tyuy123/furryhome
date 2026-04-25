<template>
  <div class="profile-page">
    <div class="profile-container">
      <div class="profile-header" :style="headerStyle">
        <div class="profile-background" v-if="userStore.userInfo?.background_url || defaultBackground">
          <img 
            v-if="userStore.userInfo?.background_url" 
            :src="getImageUrl(userStore.userInfo.background_url)" 
            :alt="'背景图'" 
            class="background-img" 
          />
          <div v-else class="default-background"></div>
          <div class="background-overlay" @click="triggerBackgroundUpload">
            <span class="camera-icon">📷</span>
            <span class="change-text">更换背景</span>
          </div>
        </div>
        <div class="default-background" v-else></div>
        
        <input 
          type="file" 
          ref="backgroundInputRef" 
          accept="image/*" 
          @change="handleBackgroundChange" 
          style="display: none;" 
        />
        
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
          
          <div class="points-section" v-if="checkInStatus">
            <div class="points-display">
              <div class="points-item">
                <span class="points-icon">⭐</span>
                <span class="points-value">{{ checkInStatus.current_points }}</span>
                <span class="points-label">当前积分</span>
              </div>
              <div class="points-item">
                <span class="points-icon">🏆</span>
                <span class="points-value">{{ checkInStatus.streak_days }}</span>
                <span class="points-label">连续签到</span>
              </div>
            </div>
            
            <div class="check-in-area">
              <button 
                class="btn-check-in"
                :class="{ 'checked-in': checkInStatus.today_checked }"
                @click="handleCheckIn"
                :disabled="checkInStatus.today_checked || checkingIn"
              >
                <span v-if="checkingIn">签到中...</span>
                <span v-else-if="checkInStatus.today_checked">✓ 今日已签到</span>
                <span v-else>📅 每日签到 (+100积分)</span>
              </button>
              <button class="btn-points-mall" @click="goPointsMall">
                🛒 积分商城
              </button>
            </div>
          </div>
          
          <div class="user-stats">
            <div class="stat-item" @click="goUserContent">
              <span class="stat-value">{{ pets.length + videos.length }}</span>
              <span class="stat-label">发布内容</span>
            </div>
            <div class="stat-item" @click="goFollowing">
              <span class="stat-value">{{ followingCount }}</span>
              <span class="stat-label">关注</span>
            </div>
            <div class="stat-item" @click="goFollowers">
              <span class="stat-value">{{ followerCount }}</span>
              <span class="stat-label">粉丝</span>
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
                  <label class="form-label">
                    手机号
                    <button 
                      v-if="!phoneEditMode"
                      type="button" 
                      class="btn-link"
                      @click="enterPhoneEditMode"
                    >
                      修改
                    </button>
                    <button 
                      v-else
                      type="button" 
                      class="btn-link"
                      @click="cancelPhoneEdit"
                    >
                      取消
                    </button>
                  </label>
                  <div class="phone-input-wrapper">
                    <input 
                      type="tel" 
                      v-model="editForm.phone" 
                      class="form-input"
                      :class="{ 'input-error': phoneError }"
                      placeholder="请输入手机号"
                      maxlength="11"
                      :disabled="!phoneEditMode"
                    />
                  </div>
                  <span v-if="phoneError" class="form-error">{{ phoneError }}</span>
                  
                  <div v-if="phoneEditMode" class="phone-verify-section">
                    <div class="form-label">新手机号验证码 <span class="required">*</span></div>
                    <div class="code-input-row">
                      <input 
                        type="text" 
                        v-model="phoneVerifyCode" 
                        class="form-input code-input"
                        :class="{ 'input-error': phoneVerifyError }"
                        placeholder="请先点击发送验证码"
                        maxlength="6"
                        :disabled="!phoneCodeSent || sendingCode"
                      />
                      <button 
                        type="button" 
                        class="btn btn-send-code"
                        :disabled="sendingCode || phoneCodeCountdown > 0 || phoneError || !editForm.phone || !phoneEditMode"
                        @click="sendPhoneCode"
                      >
                        <span v-if="phoneCodeCountdown > 0">{{ phoneCodeCountdown }}s</span>
                        <span v-else-if="sendingCode">发送中...</span>
                        <span v-else>获取验证码</span>
                      </button>
                    </div>
                    <span v-if="phoneVerifyError" class="form-error">{{ phoneVerifyError }}</span>
                    <span class="form-hint">请输入新手机号后点击获取验证码</span>
                  </div>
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
                  <select 
                    v-model="selectedProvince" 
                    class="form-input form-select"
                    @change="onProvinceChange"
                  >
                    <option value="">请选择省份</option>
                    <option v-for="p in provinces" :key="p.value" :value="p.value">
                      {{ p.label }}
                    </option>
                  </select>
                </div>
                <div class="form-group">
                  <label class="form-label">城市</label>
                  <select 
                    v-model="selectedCity" 
                    class="form-input form-select"
                    @change="onCityChange"
                    :disabled="!selectedProvince"
                  >
                    <option value="">请选择城市</option>
                    <option v-for="c in currentCities" :key="c.value" :value="c.value">
                      {{ c.label }}
                    </option>
                  </select>
                </div>
                <div class="form-group">
                  <label class="form-label">区县</label>
                  <select 
                    v-model="selectedDistrict" 
                    class="form-input form-select"
                    @change="onDistrictChange"
                    :disabled="!selectedCity"
                  >
                    <option value="">请选择区县</option>
                    <option v-for="d in currentDistricts" :key="d" :value="d">
                      {{ d }}
                    </option>
                  </select>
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
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import PetCard from '@/components/PetCard.vue'
import VideoCard from '@/components/VideoCard.vue'
import { 
  updateProfile, 
  getMyPets, 
  getMyVideos, 
  sendCode, 
  changePhone,
  updateBackground
} from '@/api/auth'
import {
  getCheckInStatus,
  checkIn
} from '@/api/points'
import { getImageUrl } from '@/utils'
import { provinces } from '@/data/regions'
import request from '@/utils/request'
import type { UserUpdateParams, Pet, Video, CheckInStatus } from '@/types'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref<'edit' | 'pets' | 'videos'>('edit')
const saving = ref(false)
const uploadingAvatar = ref(false)
const uploadingBackground = ref(false)
const loadingPets = ref(false)
const loadingVideos = ref(false)
const pets = ref<Pet[]>([])
const videos = ref<Video[]>([])
const orderCount = ref(0)
const avatarInputRef = ref<HTMLInputElement | null>(null)
const backgroundInputRef = ref<HTMLInputElement | null>(null)
const phoneError = ref<string>('')
const originalPhone = ref<string>('')
const phoneVerifyCode = ref<string>('')
const sendingCode = ref<boolean>(false)
const phoneCodeCountdown = ref<number>(0)
const phoneVerifyError = ref<string>('')
const phoneEditMode = ref<boolean>(false)
const phoneCodeSent = ref<boolean>(false)
let phoneCountdownTimer: number | null = null

const checkInStatus = ref<CheckInStatus | null>(null)
const checkingIn = ref(false)

const selectedProvince = ref('')
const selectedCity = ref('')
const selectedDistrict = ref('')

const currentCities = ref<{ value: string; label: string; districts: string[] }[]>([])
const currentDistricts = ref<string[]>([])

const defaultBackground = 'linear-gradient(135deg, #fffaf0 0%, #fff8e6 50%, #ffe4b5 100%)'

const headerStyle = computed(() => {
  if (userStore.userInfo?.background_url) {
    return {}
  }
  return { background: defaultBackground }
})

const followingCount = computed(() => {
  return userStore.userInfo?.following_count || 0
})

const followerCount = computed(() => {
  return userStore.userInfo?.follower_count || 0
})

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

const phoneRegex = /^1[3-9]\d{9}$/

const phoneChanged = computed(() => {
  return editForm.phone !== originalPhone.value && editForm.phone !== ''
})

const enterPhoneEditMode = () => {
  phoneEditMode.value = true
  phoneVerifyCode.value = ''
  phoneVerifyError.value = ''
  phoneCodeSent.value = false
  phoneError.value = ''
}

const cancelPhoneEdit = () => {
  phoneEditMode.value = false
  editForm.phone = originalPhone.value
  phoneVerifyCode.value = ''
  phoneVerifyError.value = ''
  phoneCodeSent.value = false
  phoneCodeCountdown.value = 0
  phoneError.value = ''
  if (phoneCountdownTimer) {
    clearInterval(phoneCountdownTimer)
    phoneCountdownTimer = null
  }
}

const startPhoneCountdown = () => {
  phoneCodeCountdown.value = 60
  if (phoneCountdownTimer) {
    clearInterval(phoneCountdownTimer)
  }
  phoneCountdownTimer = window.setInterval(() => {
    phoneCodeCountdown.value--
    if (phoneCodeCountdown.value <= 0) {
      if (phoneCountdownTimer) {
        clearInterval(phoneCountdownTimer)
        phoneCountdownTimer = null
      }
    }
  }, 1000)
}

const sendPhoneCode = async () => {
  if (!editForm.phone || !phoneRegex.test(editForm.phone)) {
    phoneError.value = '请输入正确的11位手机号'
    return
  }
  
  if (sendingCode.value || phoneCodeCountdown.value > 0) {
    return
  }
  
  sendingCode.value = true
  phoneError.value = ''
  phoneVerifyError.value = ''
  
  try {
    await sendCode(editForm.phone, 'change_phone')
    alert('验证码已发送！请注意查收')
    phoneCodeSent.value = true
    startPhoneCountdown()
  } catch (error) {
    console.error('Send phone code error:', error)
    alert('验证码发送失败，请稍后重试')
  } finally {
    sendingCode.value = false
  }
}

const getInitial = () => {
  const name = userStore.nickname || userStore.username
  return name ? name.charAt(0).toUpperCase() : 'U'
}

const triggerAvatarUpload = () => {
  avatarInputRef.value?.click()
}

const triggerBackgroundUpload = () => {
  backgroundInputRef.value?.click()
}

const uploadImage = async (file: File, type: 'avatar' | 'background'): Promise<string | null> => {
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    alert('不支持的图片格式，请上传 JPG、PNG、GIF 或 WebP 格式的图片')
    return null
  }
  
  const maxSize = type === 'background' ? 5 * 1024 * 1024 : 2 * 1024 * 1024
  if (file.size > maxSize) {
    alert(`图片大小超过限制，最大允许 ${maxSize / 1024 / 1024}MB`)
    return null
  }
  
  const formData = new FormData()
  formData.append('file', file)
  
  try {
    const response = await request({
      url: '/upload/image',
      method: 'post',
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      data: formData
    })
    
    const result = response as unknown as { image_url?: string; url?: string }
    return result.image_url || result.url || null
  } catch (error) {
    console.error('Image upload failed:', error)
    return null
  }
}

const handleAvatarChange = async (e: Event) => {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  
  if (!confirm('确定要更换头像吗？')) {
    input.value = ''
    return
  }
  
  uploadingAvatar.value = true
  try {
    const imageUrl = await uploadImage(file, 'avatar')
    if (imageUrl) {
      try {
        const result = await updateProfile({ avatar_url: imageUrl })
        userStore.setUserInfo(result)
        alert('头像更新成功！')
      } catch (error) {
        console.error('Update avatar failed:', error)
        alert('头像上传成功，但保存失败，请稍后再试')
      }
    }
  } finally {
    uploadingAvatar.value = false
    input.value = ''
  }
}

const handleBackgroundChange = async (e: Event) => {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  
  if (!confirm('确定要更换背景图吗？')) {
    input.value = ''
    return
  }
  
  uploadingBackground.value = true
  try {
    const imageUrl = await uploadImage(file, 'background')
    if (imageUrl) {
      try {
        const result = await updateBackground(imageUrl)
        userStore.setUserInfo(result)
        alert('背景图更新成功！')
      } catch (error) {
        console.error('Update background failed:', error)
        alert('背景图上传成功，但保存失败，请稍后再试')
      }
    }
  } finally {
    uploadingBackground.value = false
    input.value = ''
  }
}

const validatePhone = () => {
  if (!editForm.phone) {
    phoneError.value = ''
    return true
  }
  
  if (!phoneRegex.test(editForm.phone)) {
    phoneError.value = '请输入正确的11位手机号码'
    return false
  }
  
  phoneError.value = ''
  return true
}

watch(() => editForm.phone, () => {
  if (phoneError.value) {
    validatePhone()
  }
})

const onProvinceChange = () => {
  selectedCity.value = ''
  selectedDistrict.value = ''
  currentCities.value = []
  currentDistricts.value = []
  editForm.city = ''
  editForm.district = ''
  
  if (!selectedProvince.value) {
    editForm.province = ''
    return
  }
  
  const province = provinces.find(p => p.value === selectedProvince.value)
  if (province) {
    currentCities.value = province.cities
    editForm.province = selectedProvince.value
  }
}

const onCityChange = () => {
  selectedDistrict.value = ''
  currentDistricts.value = []
  editForm.district = ''
  
  if (!selectedCity.value) {
    editForm.city = ''
    return
  }
  
  const city = currentCities.value.find(c => c.value === selectedCity.value)
  if (city) {
    currentDistricts.value = city.districts
    editForm.city = selectedCity.value
  }
}

const onDistrictChange = () => {
  editForm.district = selectedDistrict.value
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
  
  originalPhone.value = user?.phone || ''
  phoneVerifyCode.value = ''
  phoneVerifyError.value = ''
  phoneCodeCountdown.value = 0
  phoneEditMode.value = false
  phoneCodeSent.value = false
  
  if (editForm.province) {
    selectedProvince.value = editForm.province
    const province = provinces.find(p => p.value === selectedProvince.value)
    if (province) {
      currentCities.value = province.cities
      
      if (editForm.city) {
        selectedCity.value = editForm.city
        const city = currentCities.value.find(c => c.value === selectedCity.value)
        if (city) {
          currentDistricts.value = city.districts
          
          if (editForm.district) {
            selectedDistrict.value = editForm.district
          }
        }
      }
    }
  }
  
  phoneError.value = ''
}

const saveProfile = async () => {
  if (!validatePhone()) {
    return
  }
  
  if (phoneEditMode.value && phoneChanged.value) {
    if (!phoneVerifyCode.value || phoneVerifyCode.value.length !== 6) {
      phoneVerifyError.value = '请输入6位验证码'
      return
    }
    phoneVerifyError.value = ''
  }
  
  saving.value = true
  try {
    if (phoneEditMode.value && phoneChanged.value) {
      await changePhone({
        new_phone: editForm.phone,
        verify_code: phoneVerifyCode.value
      })
      originalPhone.value = editForm.phone
      phoneEditMode.value = false
      phoneCodeSent.value = false
      phoneVerifyCode.value = ''
      phoneCodeCountdown.value = 0
    }
    
    const updateData: UserUpdateParams = {}
    if (editForm.nickname) updateData.nickname = editForm.nickname
    if (editForm.email) updateData.email = editForm.email
    if (editForm.bio) updateData.bio = editForm.bio
    if (editForm.tagline) updateData.tagline = editForm.tagline
    if (editForm.province) updateData.province = editForm.province
    if (editForm.city) updateData.city = editForm.city
    if (editForm.district) updateData.district = editForm.district
    if (editForm.address) updateData.address = editForm.address
    
    const hasOtherChanges = Object.keys(updateData).length > 0
    if (hasOtherChanges) {
      const result = await updateProfile(updateData)
      userStore.setUserInfo(result)
    } else if (phoneChanged.value) {
      const user = userStore.userInfo
      if (user) {
        userStore.setUserInfo({ ...user, phone: editForm.phone })
      }
    }
    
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

const goUserContent = () => {
  if (pets.value.length > 0) {
    activeTab.value = 'pets'
  } else if (videos.value.length > 0) {
    activeTab.value = 'videos'
  } else {
    alert('还没有发布内容，快去上传吧！')
  }
}

const goFollowing = () => {
  router.push('/social/following')
}

const goFollowers = () => {
  router.push('/social/followers')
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

const goPointsMall = () => {
  router.push('/points-mall')
}

const fetchCheckInStatus = async () => {
  try {
    const status = await getCheckInStatus()
    checkInStatus.value = status
  } catch (error) {
    console.error('Failed to fetch check-in status:', error)
  }
}

const handleCheckIn = async () => {
  if (checkingIn.value || checkInStatus.value?.today_checked) {
    return
  }
  
  checkingIn.value = true
  try {
    const result = await checkIn()
    checkInStatus.value = result.status
    alert(`签到成功！获得 100 积分，当前积分: ${result.status.current_points}`)
  } catch (error) {
    console.error('Check-in failed:', error)
    alert('签到失败，请稍后重试')
  } finally {
    checkingIn.value = false
  }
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
  fetchCheckInStatus()
})
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fffaf0 0%, #fff8e6 50%, #ffe4b5 100%);
  padding: 0;
}

.profile-container {
  max-width: 1000px;
  margin: 0 auto;
}

.profile-header {
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 0 0 20px 20px;
  margin-bottom: 30px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: none;
  overflow: hidden;
  position: relative;
}

.profile-background {
  width: 100%;
  height: 200px;
  position: relative;
  overflow: hidden;
  cursor: pointer;
}

.background-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.default-background {
  width: 100%;
  height: 200px;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 50%, #6bb3d9 100%);
}

.background-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.profile-background:hover .background-overlay {
  opacity: 1;
}

.change-text {
  font-size: 0.85rem;
  color: white;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  margin-top: -60px;
  z-index: 10;
}

.avatar-wrapper {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  overflow: hidden;
  border: 4px solid #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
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

.user-info-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 20px 30px 30px;
}

.user-name {
  font-size: 1.5rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.user-tagline {
  font-size: 0.95rem;
  color: #87ceeb;
  font-style: italic;
  margin: 0;
}

.user-bio {
  font-size: 0.9rem;
  color: #8b7355;
  margin: 0;
  line-height: 1.6;
  text-align: center;
  max-width: 600px;
}

.points-section {
  width: 100%;
  max-width: 500px;
  margin-top: 10px;
  padding: 15px 20px;
  background: linear-gradient(135deg, #fff8e6 0%, #fffaf0 50%, #ffe4b5 100%);
  border-radius: 12px;
  border: 2px solid #f5deb3;
}

.points-display {
  display: flex;
  justify-content: center;
  gap: 40px;
  margin-bottom: 15px;
}

.points-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.points-icon {
  font-size: 1.5rem;
}

.points-value {
  font-size: 1.8rem;
  font-weight: bold;
  color: #ff8c00;
}

.points-label {
  font-size: 0.85rem;
  color: #8b7355;
}

.check-in-area {
  display: flex;
  justify-content: center;
  gap: 15px;
}

.btn-check-in {
  padding: 10px 24px;
  font-size: 0.95rem;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, #ff8c00 0%, #ff6b35 100%);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-check-in:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 140, 0, 0.4);
}

.btn-check-in:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-check-in.checked-in {
  background: linear-gradient(135deg, #4caf50 0%, #45a049 100%);
}

.btn-points-mall {
  padding: 10px 24px;
  font-size: 0.95rem;
  font-weight: 600;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-points-mall:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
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
  align-items: center;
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
  margin: 0 20px 20px;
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

.form-error {
  font-size: 0.85rem;
  color: #ff6b6b;
  margin-top: -4px;
}

.form-select {
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%235c3a21' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 16px center;
  padding-right: 40px !important;
}

.form-select:focus {
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%2387ceeb' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
}

.form-select:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.input-error {
  border-color: #ff6b6b !important;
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

.btn-send-code {
  padding: 10px 20px;
  font-size: 0.9rem;
  font-weight: 600;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.btn-send-code:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(135, 206, 235, 0.4);
}

.btn-send-code:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.phone-verify-section {
  margin-top: 10px;
  padding: 12px;
  background: #fffaf0;
  border-radius: 10px;
  border: 1px dashed #f5deb3;
}

.code-input-row {
  display: flex;
  gap: 10px;
  margin-top: 6px;
}

.code-input {
  flex: 1;
}

.required {
  color: #ff6b6b;
  font-weight: bold;
}

.btn-link {
  background: none;
  border: none;
  color: #87ceeb;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  padding: 0 6px;
  text-decoration: underline;
  transition: color 0.2s ease;
}

.btn-link:hover {
  color: #6bb3d9;
}

.form-hint {
  display: block;
  font-size: 0.75rem;
  color: #999;
  margin-top: 4px;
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
  .profile-content {
    margin: 0 10px 10px;
  }
  
  .profile-background {
    height: 150px;
  }
  
  .default-background {
    height: 150px;
  }
  
  .avatar-section {
    margin-top: -50px;
  }
  
  .avatar-wrapper {
    width: 100px;
    height: 100px;
  }
  
  .user-info-section {
    padding: 15px 20px 25px;
  }
  
  .user-stats {
    flex-wrap: wrap;
    justify-content: center;
    gap: 20px;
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
