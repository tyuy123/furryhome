<template>
  <div class="register-page">
    <div class="auth-container">
      <div class="auth-card">
        <div class="auth-header">
          <h1 class="auth-title">{{ t('auth.register') }}</h1>
          <p class="auth-subtitle">{{ t('auth.registerSubtitle') }}</p>
        </div>
        
        <form @submit.prevent="handleRegister" class="auth-form">
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">👤</span>
              用户名
            </label>
            <input 
              v-model="form.username" 
              type="text" 
              placeholder="请输入用户名（2-50个字符）" 
              class="form-input"
              :disabled="loading"
              autocomplete="username"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">📱</span>
              手机号 <span class="required">*</span>
            </label>
            <input 
              v-model="form.phone" 
              type="tel" 
              placeholder="请输入11位手机号" 
              class="form-input"
              :disabled="loading"
              maxlength="11"
              autocomplete="tel"
            />
            <span v-if="formErrors.phone" class="form-error">{{ formErrors.phone }}</span>
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔢</span>
              图形验证码 <span class="required">*</span>
            </label>
            <div class="captcha-row">
              <input 
                v-model="form.captchaCode" 
                type="text" 
                placeholder="请输入图形验证码" 
                class="form-input captcha-input"
                :disabled="loading"
                maxlength="4"
                autocomplete="off"
              />
              <div 
                class="captcha-image" 
                @click="refreshCaptcha"
                title="点击刷新验证码"
              >
                <img 
                  v-if="captchaData.image_data" 
                  :src="captchaData.image_data" 
                  alt="验证码"
                />
                <span v-else class="captcha-loading">加载中...</span>
              </div>
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔢</span>
              短信验证码 <span class="required">*</span>
            </label>
            <div class="code-input-row">
              <input 
                v-model="form.verify_code" 
                type="text" 
                placeholder="请先点击发送验证码" 
                class="form-input code-input"
                :disabled="!codeSent || loading"
                maxlength="6"
              />
              <button 
                type="button" 
                class="btn-send-code"
                :disabled="loading || codeCountdown > 0"
                @click="handleSendCode"
              >
                <span v-if="codeCountdown > 0">{{ codeCountdown }}s</span>
                <span v-else>{{ loading ? '发送中...' : '获取验证码' }}</span>
              </button>
            </div>
            <span v-if="formErrors.verify_code" class="form-error">{{ formErrors.verify_code }}</span>
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">📧</span>
              邮箱（可选）
            </label>
            <input 
              v-model="form.email" 
              type="email" 
              placeholder="请输入邮箱" 
              class="form-input"
              :disabled="loading"
              autocomplete="email"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🏷️</span>
              昵称（可选）
            </label>
            <input 
              v-model="form.nickname" 
              type="text" 
              placeholder="请输入昵称" 
              class="form-input"
              :disabled="loading"
              autocomplete="nickname"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔒</span>
              密码 <span class="required">*</span>
            </label>
            <div class="password-input-wrapper">
              <input 
                v-model="form.password" 
                :type="showPassword ? 'text' : 'password'" 
                placeholder="请输入密码（至少6个字符）" 
                class="form-input password-input"
                :disabled="loading"
                autocomplete="new-password"
              />
              <button 
                type="button" 
                class="password-toggle"
                @click="showPassword = !showPassword"
                tabindex="-1"
              >
                {{ showPassword ? '🙈' : '👁️' }}
              </button>
            </div>
            <span v-if="formErrors.password" class="form-error">{{ formErrors.password }}</span>
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔒</span>
              确认密码 <span class="required">*</span>
            </label>
            <div class="password-input-wrapper">
              <input 
                v-model="form.confirmPassword" 
                :type="showConfirmPassword ? 'text' : 'password'" 
                placeholder="请再次输入密码" 
                class="form-input password-input"
                :disabled="loading"
                @keyup.enter="handleRegister"
                autocomplete="new-password"
              />
              <button 
                type="button" 
                class="password-toggle"
                @click="showConfirmPassword = !showConfirmPassword"
                tabindex="-1"
              >
                {{ showConfirmPassword ? '🙈' : '👁️' }}
              </button>
            </div>
            <span v-if="formErrors.confirmPassword" class="form-error">{{ formErrors.confirmPassword }}</span>
          </div>
          
          <div class="form-agreement">
            <label class="agreement-label">
              <input type="checkbox" v-model="form.agreed" :disabled="loading" />
              <span>
                {{ t('auth.agreeToTerms') }} 
                <a href="#" class="link-text">{{ t('auth.termsOfService') }}</a> {{ t('common.and') }} 
                <a href="#" class="link-text">{{ t('auth.privacyPolicy') }}</a>
              </span>
            </label>
          </div>
          
          <button 
            type="submit" 
            class="btn-submit"
            :disabled="loading"
          >
            <span v-if="loading" class="loading-spinner"></span>
            <span v-else>{{ loading ? t('auth.registering') : t('auth.register') }}</span>
          </button>
        </form>
        
        <div class="divider">
          <span class="divider-text">{{ t('auth.or') }}</span>
        </div>
        
        <div class="social-login">
          <button class="social-btn" type="button">
            <span class="social-icon">🐶</span>
            <span>{{ t('auth.wechatRegister') }}</span>
          </button>
          <button class="social-btn" type="button">
            <span class="social-icon">🐱</span>
            <span>{{ t('auth.qqRegister') }}</span>
          </button>
        </div>
        
        <div class="auth-footer">
          <span>{{ t('auth.haveAccount') }}</span>
          <router-link to="/login" class="switch-link">{{ t('auth.loginNow') }}</router-link>
        </div>
        
        <div class="back-home">
          <router-link to="/" class="back-link">{{ t('auth.backToHome') }}</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { validateEmail } from '@/utils'
import { sendCode, phoneRegister, getCaptcha } from '@/api/auth'
import type { CaptchaResponse } from '@/types'

const router = useRouter()
const { t } = useI18n()
const userStore = useUserStore()

const form = reactive({
  username: '',
  phone: '',
  verify_code: '',
  captchaCode: '',
  email: '',
  nickname: '',
  password: '',
  confirmPassword: '',
  agreed: false
})

const captchaData = reactive<CaptchaResponse>({
  captcha_id: '',
  image_data: ''
})

const formErrors = reactive<Record<string, string>>({
  phone: '',
  verify_code: '',
  password: '',
  confirmPassword: ''
})

const showPassword = ref(false)
const showConfirmPassword = ref(false)
const loading = ref(false)
const codeCountdown = ref(0)
const codeSent = ref(false)
let countdownTimer: number | null = null

const phoneRegex = /^1[3-9]\d{9}$/

const clearErrors = () => {
  formErrors.phone = ''
  formErrors.verify_code = ''
  formErrors.password = ''
  formErrors.confirmPassword = ''
}

const refreshCaptcha = async () => {
  try {
    const response = await getCaptcha('register')
    captchaData.captcha_id = response.captcha_id
    captchaData.image_data = response.image_data
  } catch (error) {
    console.error('Failed to load captcha:', error)
  }
}

onMounted(() => {
  refreshCaptcha()
})

const validateForm = (): boolean => {
  clearErrors()
  let valid = true
  
  if (!form.username || form.username.length < 2 || form.username.length > 50) {
    valid = false
  }
  
  if (!form.phone || !phoneRegex.test(form.phone)) {
    formErrors.phone = '请输入正确的11位手机号'
    valid = false
  }
  
  if (!form.captchaCode || form.captchaCode.length !== 4) {
    valid = false
  }
  
  if (!form.verify_code || form.verify_code.length !== 6) {
    formErrors.verify_code = '请输入6位验证码'
    valid = false
  }
  
  if (form.email && !validateEmail(form.email)) {
    valid = false
  }
  
  if (!form.password || form.password.length < 6) {
    formErrors.password = '密码至少6个字符'
    valid = false
  }
  
  if (!form.confirmPassword || form.password !== form.confirmPassword) {
    formErrors.confirmPassword = '两次密码不一致'
    valid = false
  }
  
  if (!form.agreed) {
    valid = false
  }
  
  return valid
}

const startCountdown = () => {
  codeCountdown.value = 60
  if (countdownTimer) {
    clearInterval(countdownTimer)
  }
  countdownTimer = window.setInterval(() => {
    codeCountdown.value--
    if (codeCountdown.value <= 0) {
      if (countdownTimer) {
        clearInterval(countdownTimer)
        countdownTimer = null
      }
    }
  }, 1000)
}

const handleSendCode = async () => {
  if (!form.phone || !phoneRegex.test(form.phone)) {
    formErrors.phone = '请输入正确的11位手机号'
    return
  }
  
  if (!form.captchaCode || form.captchaCode.length !== 4) {
    alert('请先输入图形验证码')
    return
  }
  
  if (!captchaData.captcha_id) {
    alert('验证码加载失败，请刷新页面重试')
    refreshCaptcha()
    return
  }
  
  if (codeCountdown.value > 0 || loading.value) {
    return
  }
  
  loading.value = true
  formErrors.phone = ''
  
  try {
    await sendCode(form.phone, 'register', captchaData.captcha_id, form.captchaCode)
    alert('验证码已发送！请注意查收')
    codeSent.value = true
    startCountdown()
  } catch (error: any) {
    console.error('Send code error:', error)
    alert(error.response?.data?.detail || '验证码发送失败，请稍后重试')
    refreshCaptcha()
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  if (!validateForm()) {
    return
  }
  
  if (!form.agreed) {
    alert('请阅读并同意用户协议和隐私政策')
    return
  }
  
  loading.value = true
  
  try {
    await phoneRegister({
      username: form.username,
      phone: form.phone,
      verify_code: form.verify_code,
      password: form.password,
      email: form.email || undefined,
      nickname: form.nickname || undefined,
      captcha_id: captchaData.captcha_id,
      captcha_code: form.captchaCode
    })
    
    alert('注册成功！请登录')
    router.push('/login')
  } catch (error: any) {
    console.error('Register error:', error)
    alert(error.response?.data?.detail || '注册失败，请检查输入是否正确')
    refreshCaptcha()
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: calc(100vh - 200px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}

.auth-container {
  width: 100%;
  max-width: 480px;
}

.auth-card {
  background: #fffaf0;
  border-radius: 25px;
  padding: 35px;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.15);
  border: 3px solid #ffdab9;
}

.auth-header {
  text-align: center;
  margin-bottom: 25px;
}

.logo-small {
  width: 65px;
  height: 65px;
  border-radius: 50%;
  background-color: #ffdab9;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  margin: 0 auto 12px;
  border: 2px solid #d2691e;
}

.logo-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.auth-title {
  font-size: 1.6rem;
  color: #5c3a21;
  margin-bottom: 6px;
  font-weight: bold;
}

.auth-subtitle {
  font-size: 0.9rem;
  color: #8b7355;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.9rem;
  color: #5c3a21;
  font-weight: 600;
}

.label-icon {
  font-size: 1rem;
}

.form-input {
  width: 100%;
  padding: 12px 16px;
  font-size: 0.95rem;
  border: 2px solid #f5deb3;
  border-radius: 10px;
  background-color: #fffaf0;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  box-sizing: border-box;
}

.form-input::placeholder {
  color: #a0826d;
}

.form-input:focus {
  border-color: #ffdab9;
  background-color: #fff;
  box-shadow: 0 0 0 3px rgba(255, 218, 185, 0.3);
}

.captcha-row {
  display: flex;
  gap: 10px;
  align-items: center;
}

.captcha-input {
  flex: 1;
}

.captcha-image {
  width: 120px;
  height: 44px;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  border: 2px solid #f5deb3;
  background-color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.captcha-image:hover {
  border-color: #ffdab9;
  transform: scale(1.02);
}

.captcha-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.captcha-loading {
  font-size: 0.8rem;
  color: #a0826d;
}

.password-input-wrapper {
  position: relative;
}

.password-input {
  padding-right: 50px;
}

.password-toggle {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  font-size: 1.1rem;
  cursor: pointer;
  padding: 5px;
}

.required {
  color: #ff6b6b;
  font-weight: bold;
}

.code-input-row {
  display: flex;
  gap: 10px;
}

.code-input {
  flex: 1;
}

.btn-send-code {
  padding: 0 16px;
  font-size: 0.9rem;
  font-weight: 600;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
  min-width: 100px;
}

.btn-send-code:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(135, 206, 235, 0.4);
}

.btn-send-code:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.form-error {
  font-size: 0.8rem;
  color: #ff6b6b;
  margin-top: -4px;
}

.code-hint {
  font-size: 0.75rem;
  color: #999;
  margin-top: -4px;
}

.form-agreement {
  margin-top: 5px;
}

.agreement-label {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  cursor: pointer;
  color: #5c3a21;
  font-size: 0.85rem;
  line-height: 1.5;
}

.agreement-label input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: #ff6b6b;
  margin-top: 2px;
  flex-shrink: 0;
}

.link-text {
  color: #ff6b6b;
  text-decoration: none;
  font-weight: 600;
}

.link-text:hover {
  text-decoration: underline;
}

.btn-submit {
  width: 100%;
  padding: 13px;
  font-size: 1.05rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #ffdab9 0%, #ffcba4 100%);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.btn-submit:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 18px rgba(255, 218, 185, 0.5);
}

.btn-submit:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(92, 58, 33, 0.3);
  border-top-color: #5c3a21;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.divider {
  display: flex;
  align-items: center;
  margin: 20px 0;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background-color: #f5deb3;
}

.divider-text {
  padding: 0 12px;
  color: #a0826d;
  font-size: 0.8rem;
}

.social-login {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.social-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 9px 18px;
  background-color: #fffaf0;
  border: 2px solid #f5deb3;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #5c3a21;
  font-size: 0.85rem;
}

.social-btn:hover {
  background-color: #ffe4b5;
  transform: translateY(-2px);
}

.social-icon {
  font-size: 1.1rem;
}

.auth-footer {
  text-align: center;
  margin-top: 20px;
  color: #8b7355;
  font-size: 0.85rem;
}

.switch-link {
  color: #ff6b6b;
  text-decoration: none;
  font-weight: 600;
  margin-left: 4px;
  transition: color 0.3s ease;
}

.switch-link:hover {
  color: #e55555;
}

.back-home {
  text-align: center;
  margin-top: 15px;
}

.back-link {
  color: #8b7355;
  text-decoration: none;
  font-size: 0.9rem;
  transition: color 0.3s ease;
}

.back-link:hover {
  color: #5c3a21;
}

@media (max-width: 480px) {
  .auth-card {
    padding: 25px 18px;
    border-radius: 18px;
  }
  
  .auth-title {
    font-size: 1.4rem;
  }
  
  .form-input {
    padding: 11px 14px;
  }
  
  .social-login {
    flex-direction: column;
  }
  
  .social-btn {
    justify-content: center;
  }
  
  .captcha-row {
    flex-direction: column;
  }
  
  .captcha-image {
    width: 100%;
    height: 46px;
  }
}
</style>
