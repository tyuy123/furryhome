<template>
  <div class="video-upload-page">
    <div class="page-header">
      <button class="btn btn-back" @click="goBack">← {{ t('common.back') }}</button>
      <h1 class="page-title">{{ t('video.uploadTitle') }}</h1>
      <div class="placeholder"></div>
    </div>
    
    <div class="upload-container">
      <div class="upload-form">
        <div class="upload-field video-field">
          <label class="upload-label">{{ t('video.selectVideo') }} <span class="required">*</span></label>
          <div 
            class="upload-area" 
            :class="{ 'has-video': previewVideo }"
            @click="triggerFileInput"
          >
            <input 
              type="file" 
              ref="fileInputRef"
              accept="video/mp4,video/webm,video/mov,video/quicktime"
              @change="handleFileChange"
              style="display: none;"
            />
            
            <div v-if="!previewVideo" class="upload-placeholder">
              <span class="upload-icon">🎬</span>
              <span class="upload-text">{{ t('video.selectVideoPlaceholder') }}</span>
              <span class="upload-hint">{{ t('video.videoType') }}</span>
              <span class="upload-hint">{{ t('video.videoSize') }}</span>
            </div>
            
            <div v-else class="video-preview-container">
              <video 
                class="preview-video" 
                :src="previewVideo" 
                controls
                @loadedmetadata="onVideoLoaded"
              >
                您的浏览器不支持视频播放。
              </video>
              
              <div v-if="thumbnailGenerated" class="thumbnail-preview">
                <div class="thumbnail-label">{{ t('video.autoThumbnail') }}</div>
                <img :src="thumbnailDataUrl" class="thumbnail-img" alt="缩略图" />
              </div>
            </div>
          </div>
          <p v-if="fileError" class="error-text">{{ fileError }}</p>
          <p v-if="extractingThumbnail" class="extracting-text">
            <span class="spinner"></span>
            {{ t('video.generatingThumbnail') }}
          </p>
        </div>
        
        <div class="upload-field">
          <label class="upload-label">{{ t('video.videoTitle') }} <span class="required">*</span></label>
          <input 
            type="text" 
            v-model="form.title"
            class="upload-input"
            :placeholder="t('video.videoTitle')"
          />
        </div>
        
        <div class="upload-field">
          <label class="upload-label">{{ t('video.videoDesc') }}</label>
          <textarea 
            v-model="form.description"
            class="upload-textarea"
            :placeholder="t('video.videoDesc')"
            rows="4"
          ></textarea>
        </div>
        
        <div class="upload-field">
          <label class="upload-label">{{ t('video.shareToPet') }} ({{ t('common.none') }})</label>
          <select 
            v-model="form.pet_id" 
            class="upload-select"
          >
            <option :value="null">{{ t('video.selectPet') }}</option>
            <option v-for="pet in userPets" :key="pet.id" :value="pet.id">
              {{ pet.name }}
            </option>
          </select>
        </div>
        
        <div class="upload-footer">
          <button 
            class="btn btn-primary submit-btn" 
            :disabled="!canSubmit || uploading"
            @click="handleSubmit"
          >
            <span v-if="uploading">{{ t('upload.uploading') }}...</span>
            <span v-else>{{ t('common.submit') }}</span>
          </button>
        </div>
      </div>
    </div>
    
    <canvas ref="canvasRef" style="display: none;"></canvas>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { uploadVideo } from '@/api/video'
import { getPets } from '@/api/pet'
import type { Pet } from '@/types'

const router = useRouter()
const { t } = useI18n()
const userStore = useUserStore()

const fileInputRef = ref<HTMLInputElement | null>(null)
const canvasRef = ref<HTMLCanvasElement | null>(null)
const selectedFile = ref<File | null>(null)
const previewVideo = ref<string | null>(null)
const thumbnailDataUrl = ref<string>('')
const thumbnailFile = ref<File | null>(null)
const thumbnailGenerated = ref(false)
const extractingThumbnail = ref(false)
const fileError = ref<string>('')
const uploading = ref(false)
const userPets = ref<Pet[]>([])

const form = reactive({
  title: '',
  description: '',
  pet_id: null as number | null
})

const canSubmit = computed(() => {
  return selectedFile.value && form.title.trim()
})

const goBack = () => {
  router.back()
}

const triggerFileInput = () => {
  fileInputRef.value?.click()
}

const handleFileChange = (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  
  fileError.value = ''
  thumbnailGenerated.value = false
  thumbnailDataUrl.value = ''
  thumbnailFile.value = null
  
  if (file) {
    const allowedTypes = ['video/mp4', 'video/webm', 'video/quicktime', 'video/mov', 'video/x-matroska']
    if (!allowedTypes.includes(file.type)) {
      fileError.value = t('video.videoType')
      return
    }
    
    const maxSize = 100 * 1024 * 1024
    if (file.size > maxSize) {
      fileError.value = t('video.videoSize')
      return
    }
    
    selectedFile.value = file
    
    const reader = new FileReader()
    reader.onload = (e) => {
      previewVideo.value = e.target?.result as string
    }
    reader.readAsDataURL(file)
  }
}

const onVideoLoaded = (event: Event) => {
  const video = event.target as HTMLVideoElement
  generateThumbnail(video)
}

const generateThumbnail = (video: HTMLVideoElement) => {
  if (!canvasRef.value) return
  
  extractingThumbnail.value = true
  
  const canvas = canvasRef.value
  const ctx = canvas.getContext('2d')
  
  if (!ctx) {
    extractingThumbnail.value = false
    return
  }
  
  const width = 640
  const height = Math.round(width * video.videoHeight / video.videoWidth)
  
  canvas.width = width
  canvas.height = height
  
  const seekTime = 0.5
  video.currentTime = seekTime
  
  const onSeeked = () => {
    ctx.drawImage(video, 0, 0, width, height)
    
    thumbnailDataUrl.value = canvas.toDataURL('image/jpeg', 0.85)
    
    canvas.toBlob((blob) => {
      if (blob && selectedFile.value) {
        const ext = selectedFile.value.name
          ? selectedFile.value.name.substring(selectedFile.value.name.lastIndexOf('.')) || '.mp4'
          : '.mp4'
        const filename = `thumb_${Date.now()}_${ext.replace('.', '')}.jpg`
        thumbnailFile.value = new File([blob], filename, { type: 'image/jpeg' })
        thumbnailGenerated.value = true
      }
      extractingThumbnail.value = false
    }, 'image/jpeg', 0.85)
    
    video.removeEventListener('seeked', onSeeked)
  }
  
  video.addEventListener('seeked', onSeeked)
}

const fetchUserPets = async () => {
  try {
    if (!userStore.isLoggedIn) return
    
    const pets = await getPets()
    if (pets) {
      userPets.value = (pets as unknown as Pet[]).filter(p => p.owner_id === userStore.userId)
    }
  } catch (error) {
    console.error('Failed to fetch user pets:', error)
  }
}

const handleSubmit = async () => {
  if (!canSubmit.value || uploading.value) return
  
  if (!userStore.isLoggedIn) {
    alert(t('error.unauthorized'))
    router.push('/login')
    return
  }
  
  uploading.value = true
  
  try {
    if (!selectedFile.value) return
    
    const result = await uploadVideo(
      selectedFile.value, 
      thumbnailFile.value,
      {
        title: form.title,
        description: form.description || undefined,
        pet_id: form.pet_id || undefined
      }
    )
    
    alert(t('video.uploadSuccess') + '. ' + t('video.waitForReview'))
    
    router.push('/videos/my')
    
  } catch (error) {
    console.error('Upload failed:', error)
    const err = error as Error
    alert(err.message || t('video.uploadFailed'))
  } finally {
    uploading.value = false
  }
}

onMounted(() => {
  fetchUserPets()
})
</script>

<style scoped>
.video-upload-page {
  padding: 40px;
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 2rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.placeholder {
  width: 80px;
}

.btn {
  padding: 10px 20px;
  font-size: 1rem;
  font-weight: bold;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-back {
  background-color: #f0f0f0;
  color: #666;
}

.btn-back:hover {
  background-color: #e0e0e0;
}

.btn-primary {
  background-color: #add8e6;
  color: #5c3a21;
}

.btn-primary:hover:not(:disabled) {
  background-color: #87ceeb;
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.upload-container {
  background-color: white;
  border-radius: 20px;
  padding: 40px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.upload-form {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.upload-field {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.upload-label {
  font-size: 1rem;
  font-weight: 600;
  color: #5c3a21;
}

.required {
  color: #ff6b6b;
}

.upload-area {
  border: 2px dashed #d4c5b8;
  border-radius: 15px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.upload-area:hover {
  border-color: #add8e6;
  background-color: #f0f8ff;
}

.upload-area.has-video {
  padding: 20px;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.upload-icon {
  font-size: 4rem;
}

.upload-text {
  font-size: 1.2rem;
  color: #5c3a21;
  font-weight: 500;
}

.upload-hint {
  font-size: 0.85rem;
  color: #999;
}

.video-preview-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
  align-items: center;
}

.preview-video {
  width: 100%;
  max-height: 400px;
  border-radius: 10px;
}

.thumbnail-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 15px;
  background-color: #f5f5f5;
  border-radius: 10px;
  width: 100%;
}

.thumbnail-label {
  font-size: 0.9rem;
  color: #666;
  font-weight: 500;
}

.thumbnail-img {
  width: 200px;
  height: auto;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.upload-input,
.upload-select,
.upload-textarea {
  padding: 12px 16px;
  border: 1px solid #d4c5b8;
  border-radius: 10px;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.3s ease;
}

.upload-input:focus,
.upload-select:focus,
.upload-textarea:focus {
  border-color: #add8e6;
}

.upload-textarea {
  resize: vertical;
  min-height: 100px;
  font-family: inherit;
}

.upload-select {
  background-color: white;
  cursor: pointer;
}

.error-text {
  color: #ff6b6b;
  font-size: 0.9rem;
  margin: 0;
}

.extracting-text {
  color: #666;
  font-size: 0.9rem;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: center;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid #f0f0f0;
  border-top-color: #add8e6;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.upload-footer {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.submit-btn {
  padding: 15px 50px;
  font-size: 1.1rem;
}

@media (max-width: 768px) {
  .video-upload-page {
    padding: 20px;
  }
  
  .page-title {
    font-size: 1.5rem;
  }
  
  .upload-container {
    padding: 20px;
  }
  
  .upload-area {
    padding: 20px;
  }
  
  .thumbnail-img {
    width: 150px;
  }
  
  .submit-btn {
    width: 100%;
  }
}
</style>
