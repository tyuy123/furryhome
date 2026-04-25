<template>
  <div class="login-page">
    <div class="auth-container">
      <div class="auth-card">
        <div class="auth-header">
          <h1 class="auth-title">{{ t('auth.login') }}</h1>
          <p class="auth-subtitle">{{ t('auth.loginSubtitle') }}</p>
        </div>
        
        <form @submit.prevent="handleLogin" class="auth-form">
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">👤</span>
              {{ t('auth.username') }}
            </label>
            <input 
              v-model="form.username" 
              type="text" 
              :placeholder="t('auth.usernameRequired')" 
              class="form-input"
              :disabled="loading"
              autocomplete="username"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔒</span>
              {{ t('auth.password') }}
            </label>
            <div class="password-input-wrapper">
              <input 
                v-model="form.password" 
                :type="showPassword ? 'text' : 'password'" 
                :placeholder="t('auth.passwordRequired')" 
                class="form-input password-input"
                :disabled="loading"
                @keyup.enter="handleLogin"
                autocomplete="current-password"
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
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔢</span>
              验证码
            </label>
            <div class="captcha-row">
              <input 
                v-model="form.captchaCode" 
                type="text" 
                placeholder="请输入验证码" 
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
          
          <div class="form-options">
            <label class="remember-me">
              <input type="checkbox" v-model="form.remember" />
              <span>{{ t('auth.rememberMe') }}</span>
            </label>
            <router-link to="/forgot-password" class="forgot-password">{{ t('auth.forgotPassword') }}</router-link>
          </div>
          
          <button 
            type="submit" 
            class="btn-submit"
            :disabled="loading"
          >
            <span v-if="loading" class="loading-spinner"></span>
            <span v-else>{{ loading ? t('auth.loggingIn') : t('auth.login') }}</span>
          </button>
        </form>
        
        <div class="divider">
          <span class="divider-text">{{ t('auth.or') }}</span>
        </div>
        
        <div class="social-login">
          <button class="social-btn" type="button">
            <span class="social-icon">🐶</span>
            <span>{{ t('auth.wechatLogin') }}</span>
          </button>
          <button class="social-btn" type="button">
            <span class="social-icon">🐱</span>
            <span>{{ t('auth.qqLogin') }}</span>
          </button>
        </div>
        
        <div class="auth-footer">
          <span>{{ t('auth.noAccount') }}</span>
          <router-link to="/register" class="switch-link">{{ t('auth.registerNow') }}</router-link>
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
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { getCaptcha, loginWithCaptcha } from '@/api/auth'
import type { CaptchaResponse } from '@/types'

const router = useRouter()
const route = useRoute()
const { t } = useI18n()
const userStore = useUserStore()

const form = reactive({
  username: '',
  password: '',
  captchaCode: '',
  remember: false
})

const captchaData = reactive<CaptchaResponse>({
  captcha_id: '',
  image_data: ''
})

const showPassword = ref(false)
const loading = ref(false)

const refreshCaptcha = async () => {
  try {
    const response = await getCaptcha('login')
    captchaData.captcha_id = response.captcha_id
    captchaData.image_data = response.image_data
  } catch (error) {
    console.error('Failed to load captcha:', error)
  }
}

onMounted(() => {
  refreshCaptcha()
})

const handleLogin = async () => {
  if (!form.username || !form.password) {
    alert(t('auth.pleaseEnterUsernamePassword'))
    return
  }
  
  if (!form.captchaCode) {
    alert('请输入验证码')
    return
  }
  
  if (!captchaData.captcha_id) {
    alert('验证码加载失败，请刷新页面重试')
    return
  }
  
  loading.value = true
  
  try {
    const response = await loginWithCaptcha({
      username: form.username,
      password: form.password,
      captcha_id: captchaData.captcha_id,
      captcha_code: form.captchaCode
    })
    
    userStore.setToken(response.access_token)
    if (form.remember) {
      localStorage.setItem('token', response.access_token)
    }
    
    const redirect = route.query.redirect || '/'
    router.push(redirect as string)
  } catch (error: any) {
    console.error('Login error:', error)
    alert(error.response?.data?.detail || t('auth.loginFailed'))
    refreshCaptcha()
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: calc(100vh - 200px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}

.auth-container {
  width: 100%;
  max-width: 450px;
}

.auth-card {
  background: #fffaf0;
  border-radius: 25px;
  padding: 40px;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.15);
  border: 3px solid #ffe4b5;
}

.auth-header {
  text-align: center;
  margin-bottom: 30px;
}

.logo-small {
  width: 70px;
  height: 70px;
  border-radius: 50%;
  background-color: #ffe4b5;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  margin: 0 auto 15px;
  border: 2px solid #d2691e;
}

.logo-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.auth-title {
  font-size: 1.8rem;
  color: #5c3a21;
  margin-bottom: 8px;
  font-weight: bold;
}

.auth-subtitle {
  font-size: 0.95rem;
  color: #8b7355;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.95rem;
  color: #5c3a21;
  font-weight: 600;
}

.label-icon {
  font-size: 1.1rem;
}

.form-input {
  width: 100%;
  padding: 14px 18px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 12px;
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
  border-color: #add8e6;
  background-color: #fff;
  box-shadow: 0 0 0 3px rgba(173, 216, 230, 0.3);
}

.captcha-row {
  display: flex;
  gap: 12px;
  align-items: center;
}

.captcha-input {
  flex: 1;
}

.captcha-image {
  width: 120px;
  height: 48px;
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
  border-color: #add8e6;
  transform: scale(1.02);
}

.captcha-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.captcha-loading {
  font-size: 0.85rem;
  color: #a0826d;
}

.password-input-wrapper {
  position: relative;
}

.password-input {
  padding-right: 55px;
}

.password-toggle {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  font-size: 1.2rem;
  cursor: pointer;
  padding: 5px;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.remember-me {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  color: #5c3a21;
  font-size: 0.9rem;
}

.remember-me input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: #87ceeb;
}

.forgot-password {
  color: #87ceeb;
  text-decoration: none;
  font-size: 0.9rem;
  transition: color 0.3s ease;
}

.forgot-password:hover {
  color: #4682b4;
}

.btn-submit {
  width: 100%;
  padding: 14px;
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.btn-submit:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 18px rgba(135, 206, 235, 0.4);
}

.btn-submit:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.loading-spinner {
  width: 18px;
  height: 18px;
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
  margin: 25px 0;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background-color: #f5deb3;
}

.divider-text {
  padding: 0 15px;
  color: #a0826d;
  font-size: 0.85rem;
}

.social-login {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.social-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  background-color: #fffaf0;
  border: 2px solid #f5deb3;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #5c3a21;
  font-size: 0.9rem;
}

.social-btn:hover {
  background-color: #ffe4b5;
  transform: translateY(-2px);
}

.social-icon {
  font-size: 1.2rem;
}

.auth-footer {
  text-align: center;
  margin-top: 25px;
  color: #8b7355;
  font-size: 0.9rem;
}

.switch-link {
  color: #87ceeb;
  text-decoration: none;
  font-weight: 600;
  margin-left: 4px;
  transition: color 0.3s ease;
}

.switch-link:hover {
  color: #4682b4;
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
    padding: 25px 20px;
    border-radius: 20px;
  }
  
  .auth-title {
    font-size: 1.5rem;
  }
  
  .form-options {
    flex-direction: column;
    gap: 10px;
    align-items: flex-start;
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
    height: 50px;
  }
}
</style>
