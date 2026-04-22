<template>
  <div class="register-page">
    <div class="auth-container">
      <div class="auth-card">
        <div class="auth-header">
          <div class="logo-small">
            <img src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20paw%20cartoon%20icon%20circle%20logo&image_size=square" :alt="t('common.home')" class="logo-img" />
          </div>
          <h1 class="auth-title">{{ t('auth.register') }}</h1>
          <p class="auth-subtitle">{{ t('auth.registerSubtitle') }}</p>
        </div>
        
        <form @submit.prevent="handleRegister" class="auth-form">
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">👤</span>
              {{ t('auth.username') }}
            </label>
            <input 
              v-model="form.username" 
              type="text" 
              :placeholder="t('auth.usernamePlaceholder')" 
              class="form-input"
              :disabled="loading"
              autocomplete="username"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">📧</span>
              {{ t('auth.email') }}
            </label>
            <input 
              v-model="form.email" 
              type="email" 
              :placeholder="t('auth.emailPlaceholder')" 
              class="form-input"
              :disabled="loading"
              autocomplete="email"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🏷️</span>
              {{ t('auth.nicknameOptional') }}
            </label>
            <input 
              v-model="form.nickname" 
              type="text" 
              :placeholder="t('auth.nicknamePlaceholder')" 
              class="form-input"
              :disabled="loading"
              autocomplete="nickname"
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
                :placeholder="t('auth.passwordPlaceholder')" 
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
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔒</span>
              {{ t('auth.confirmPassword') }}
            </label>
            <div class="password-input-wrapper">
              <input 
                v-model="form.confirmPassword" 
                :type="showConfirmPassword ? 'text' : 'password'" 
                :placeholder="t('auth.confirmPasswordPlaceholder')" 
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
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { validateEmail } from '@/utils'

const router = useRouter()
const { t } = useI18n()
const userStore = useUserStore()

const form = reactive({
  username: '',
  email: '',
  nickname: '',
  password: '',
  confirmPassword: '',
  agreed: false
})

const showPassword = ref(false)
const showConfirmPassword = ref(false)
const loading = ref(false)

const handleRegister = async () => {
  if (!form.username || !form.email || !form.password || !form.confirmPassword) {
    alert(t('auth.pleaseFillAllFields'))
    return
  }
  
  if (form.username.length < 2 || form.username.length > 50) {
    alert(t('auth.usernameLengthError'))
    return
  }
  
  if (!validateEmail(form.email)) {
    alert(t('auth.invalidEmail'))
    return
  }
  
  if (form.password.length < 6) {
    alert(t('auth.passwordLengthError'))
    return
  }
  
  if (form.password !== form.confirmPassword) {
    alert(t('auth.passwordsNotMatch'))
    return
  }
  
  if (!form.agreed) {
    alert(t('auth.pleaseAgreeTerms'))
    return
  }
  
  loading.value = true
  
  try {
    await userStore.registerAction({
      username: form.username,
      email: form.email,
      password: form.password,
      nickname: form.nickname || undefined
    })
    
    alert(t('auth.registerSuccess'))
    router.push('/login')
  } catch (error) {
    console.error('Register error:', error)
    alert(t('auth.registerFailed'))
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
}
</style>
