<template>
  <Teleport to="body">
    <div v-if="isOpen" class="share-overlay" @click="handleOverlayClick">
      <div class="share-modal" @click.stop>
        <div class="share-header">
          <h3 class="share-title">{{ t('common.share') }}</h3>
          <button class="btn-close" @click="close">
            <span class="close-icon">×</span>
          </button>
        </div>
        
        <div v-if="!isWeChatBrowser && showQRCode" class="qrcode-section">
          <div class="qrcode-title">{{ t('share.scanQRCode') }}</div>
          <div class="qrcode-image-wrapper">
            <img :src="qrCodeUrl" :alt="t('share.qrcode')" class="qrcode-image" @load="onQRCodeLoad" @error="onQRCodeError" />
            <div v-if="qrcodeLoading" class="qrcode-loading">
              <div class="loading-spinner"></div>
              <span>{{ t('share.generating') }}</span>
            </div>
          </div>
          <div class="qrcode-tip">{{ t('share.scanWithWeChat') }}</div>
          <button class="btn-toggle-qrcode" @click="showQRCode = false">
            {{ t('share.otherShareOptions') }}
          </button>
        </div>
        
        <template v-else>
          <div class="share-options">
            <button class="share-option share-wechat" @click="handleWeChatShare">
              <span class="share-icon share-icon-wechat">
                <svg viewBox="0 0 1024 1024" class="wechat-icon">
                  <path d="M512 64C264.6 64 64 264.6 64 512s200.6 448 448 448 448-200.6 448-448S759.4 64 512 64z m224 544c0 17.7-14.3 32-32 32H320c-17.7 0-32-14.3-32-32s14.3-32 32-32h384c17.7 0 32 14.3 32 32z m-32-128c0 17.7-14.3 32-32 32H352c-17.7 0-32-14.3-32-32s14.3-32 32-32h320c17.7 0 32 14.3 32 32z" fill="#07C160"></path>
                </svg>
              </span>
              <span class="share-label">{{ t('share.weChat') }}</span>
            </button>
            
            <button class="share-option share-qq" @click="shareToQQ">
              <span class="share-icon share-icon-qq">🐧</span>
              <span class="share-label">{{ t('share.qq') }}</span>
            </button>
            
            <button class="share-option share-link" @click="copyLink">
              <span class="share-icon share-icon-link">🔗</span>
              <span class="share-label">{{ t('share.copyLink') }}</span>
            </button>
          </div>
          
          <div class="share-link-section" v-if="shareUrl">
            <div class="share-link-label">{{ t('share.link') }}：</div>
            <div class="share-link-input-wrapper">
              <input type="text" :value="displayShareUrl" readonly class="share-link-input" />
              <button class="btn-copy" @click="copyLink">
                {{ copied ? t('share.copied') : t('share.copy') }}
              </button>
            </div>
          </div>
          
          <div class="share-tip" v-if="isWeChatBrowser">
            <span class="tip-icon">💡</span>
            <span class="tip-text">{{ t('share.weChatTip') }}</span>
          </div>
          
          <div class="share-tip" v-else>
            <span class="tip-icon">📱</span>
            <span class="tip-text">{{ t('share.mobileTip') }}</span>
          </div>
        </template>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { copyToClipboard } from '@/utils'

interface ShareProps {
  isOpen: boolean
  title: string
  description?: string
  imageUrl?: string
  shareUrl?: string
}

const props = defineProps<ShareProps>()
const emit = defineEmits<{
  (e: 'update:isOpen', value: boolean): void
  (e: 'close'): void
}>()

const { t } = useI18n()
const copied = ref(false)
const copyTimeout = ref<ReturnType<typeof setTimeout> | null>(null)
const isWeChatBrowser = ref(false)
const showQRCode = ref(false)
const qrcodeLoading = ref(true)
const qrcodeError = ref(false)

const localIP = ref<string>('')

const getLocalIP = async () => {
  try {
    const pc = new RTCPeerConnection({
      iceServers: []
    })
    
    pc.createDataChannel('')
    
    pc.onicecandidate = (e) => {
      if (e.candidate && e.candidate.candidate) {
        const ipRegex = /([0-9]{1,3}(\.[0-9]{1,3}){3})/
        const match = ipRegex.exec(e.candidate.candidate)
        if (match && !match[1].startsWith('127.')) {
          localIP.value = match[1]
        }
      }
    }
    
    const offer = await pc.createOffer()
    await pc.setLocalDescription(offer)
    
    setTimeout(() => {
      pc.close()
    }, 1000)
  } catch {
    // Ignore errors
  }
}

const displayShareUrl = computed(() => {
  const url = props.shareUrl || window.location.href
  if (url.includes('localhost') && localIP.value) {
    return url.replace('localhost', localIP.value)
  }
  return url
})

const shareUrl = computed(() => {
  return displayShareUrl.value
})

const shareTitle = computed(() => {
  return props.title || document.title
})

const shareDescription = computed(() => {
  return props.description || ''
})

const qrCodeUrl = computed(() => {
  const encodedUrl = encodeURIComponent(shareUrl.value)
  return `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodedUrl}&margin=10`
})

const onQRCodeLoad = () => {
  qrcodeLoading.value = false
}

const onQRCodeError = () => {
  qrcodeLoading.value = false
  qrcodeError.value = true
}

onMounted(() => {
  checkWeChatBrowser()
  getLocalIP()
})

const checkWeChatBrowser = () => {
  const ua = navigator.userAgent.toLowerCase()
  isWeChatBrowser.value = ua.includes('micromessenger')
}

const close = () => {
  emit('update:isOpen', false)
  emit('close')
  if (copyTimeout.value) {
    clearTimeout(copyTimeout.value)
  }
  copied.value = false
  qrcodeLoading.value = true
  qrcodeError.value = false
}

const handleOverlayClick = () => {
  close()
}

const copyLink = async () => {
  const success = await copyToClipboard(shareUrl.value)
  if (success) {
    copied.value = true
    if (copyTimeout.value) {
      clearTimeout(copyTimeout.value)
    }
    copyTimeout.value = setTimeout(() => {
      copied.value = false
    }, 2000)
  }
}

const handleWeChatShare = () => {
  if (isWeChatBrowser.value) {
    const shareData = {
      title: shareTitle.value,
      desc: shareDescription.value,
      link: shareUrl.value,
      imgUrl: props.imageUrl || ''
    }
    
    if (typeof window !== 'undefined' && (window as any).wx) {
      const wx = (window as any).wx
      if (wx.ready) {
        wx.ready(() => {
          wx.updateAppMessageShareData({
            title: shareData.title,
            desc: shareData.desc,
            link: shareData.link,
            imgUrl: shareData.imgUrl,
            success: () => {
              close()
            }
          })
          
          wx.updateTimelineShareData({
            title: shareData.title,
            link: shareData.link,
            imgUrl: shareData.imgUrl,
            success: () => {
              close()
            }
          })
        })
      }
    }
  }
  
  showQRCode.value = true
}

const shareToQQ = () => {
  const qqShareUrl = new URL('https://connect.qq.com/widget/shareqq/index.html')
  qqShareUrl.searchParams.set('url', shareUrl.value)
  qqShareUrl.searchParams.set('title', shareTitle.value)
  qqShareUrl.searchParams.set('desc', shareDescription.value)
  if (props.imageUrl) {
    qqShareUrl.searchParams.set('pics', props.imageUrl)
  }
  
  window.open(qqShareUrl.toString(), '_blank', 'width=600,height=500')
  close()
}

watch(() => props.isOpen, (newVal) => {
  if (newVal) {
    document.body.style.overflow = 'hidden'
    showQRCode.value = false
    qrcodeLoading.value = true
    qrcodeError.value = false
  } else {
    document.body.style.overflow = ''
  }
})
</script>

<style scoped>
.share-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.2s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.share-modal {
  background-color: #fff;
  border-radius: 16px 16px 0 0;
  width: 100%;
  max-width: 500px;
  max-height: 80vh;
  overflow-y: auto;
  animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
  from {
    transform: translateY(100%);
  }
  to {
    transform: translateY(0);
  }
}

.share-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.share-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.btn-close {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-icon {
  font-size: 24px;
  color: #999;
  line-height: 1;
}

.btn-close:hover .close-icon {
  color: #666;
}

.share-options {
  display: flex;
  justify-content: space-around;
  padding: 24px 20px;
  gap: 16px;
}

.share-option {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  background: none;
  border: none;
  cursor: pointer;
  padding: 8px;
  border-radius: 8px;
  transition: background-color 0.2s;
}

.share-option:hover {
  background-color: #f5f5f5;
}

.share-icon {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.share-icon-wechat {
  background-color: #07c160;
  color: #fff;
}

.wechat-icon {
  width: 32px;
  height: 32px;
}

.share-icon-qq {
  background-color: #12b7f5;
  color: #fff;
}

.share-icon-link {
  background-color: #666;
  color: #fff;
}

.share-label {
  font-size: 13px;
  color: #666;
}

.share-link-section {
  padding: 16px 20px;
  border-top: 1px solid #f0f0f0;
}

.share-link-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.share-link-input-wrapper {
  display: flex;
  gap: 8px;
}

.share-link-input {
  flex: 1;
  padding: 10px 12px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  font-size: 13px;
  color: #666;
  background-color: #fafafa;
  outline: none;
  overflow: hidden;
  text-overflow: ellipsis;
}

.btn-copy {
  padding: 10px 20px;
  background-color: #ff6b6b;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: background-color 0.2s;
  white-space: nowrap;
}

.btn-copy:hover {
  background-color: #ff5252;
}

.share-tip {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background-color: #fff8e1;
  margin: 16px 20px 20px;
  border-radius: 8px;
}

.tip-icon {
  font-size: 16px;
}

.tip-text {
  font-size: 13px;
  color: #f57c00;
}

.qrcode-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px 20px;
  gap: 16px;
}

.qrcode-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.qrcode-image-wrapper {
  position: relative;
  width: 220px;
  height: 220px;
  border: 4px solid #f0f0f0;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #fff;
}

.qrcode-image {
  width: 200px;
  height: 200px;
}

.qrcode-loading {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background-color: #fff;
  border-radius: 8px;
  gap: 12px;
}

.loading-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #f0f0f0;
  border-top-color: #07c160;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.qrcode-tip {
  font-size: 13px;
  color: #666;
  text-align: center;
}

.btn-toggle-qrcode {
  padding: 10px 24px;
  background-color: #f0f0f0;
  color: #666;
  border: none;
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-toggle-qrcode:hover {
  background-color: #e0e0e0;
  color: #333;
}

@media (min-width: 768px) {
  .share-overlay {
    align-items: center;
  }
  
  .share-modal {
    border-radius: 16px;
    max-height: none;
  }
}
</style>
