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
        
        <div class="share-options">
          <button class="share-option share-wechat" @click="shareToWeChat">
            <span class="share-icon share-icon-wechat">💬</span>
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
            <input type="text" :value="shareUrl" readonly class="share-link-input" />
            <button class="btn-copy" @click="copyLink">
              {{ copied ? t('share.copied') : t('share.copy') }}
            </button>
          </div>
        </div>
        
        <div class="share-tip" v-if="isWeChatBrowser">
          <span class="tip-icon">💡</span>
          <span class="tip-text">{{ t('share.weChatTip') }}</span>
        </div>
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

const shareUrl = computed(() => {
  return props.shareUrl || window.location.href
})

const shareTitle = computed(() => {
  return props.title || document.title
})

const shareDescription = computed(() => {
  return props.description || ''
})

onMounted(() => {
  checkWeChatBrowser()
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

const shareToWeChat = () => {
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
  
  copyLink()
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
