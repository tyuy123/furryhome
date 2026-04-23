<template>
  <div class="forgot-password-page">
    <div class="auth-container">
      <div class="auth-card">
        <div class="auth-header">
          <h1 class="auth-title">忘记密码</h1>
          <p class="auth-subtitle">请输入注册时使用的手机号</p>
        </div>
        
        <form @submit.prevent="handleReset" class="auth-form">
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">👤</span>
              用户名 <span class="required">*</span>
            </label>
            <input 
              v-model="form.username" 
              type="text" 
              placeholder="请输入注册时的用户名" 
              class="form-input"
              :disabled="loading || success"
              autocomplete="username"
            />
            <span v-if="formErrors.username" class="form-error">{{ formErrors.username }}</span>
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
              :disabled="loading || success"
              maxlength="11"
              autocomplete="tel"
            />
            <span v-if="formErrors.phone" class="form-error">{{ formErrors.phone }}</span>
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔢</span>
              验证码 <span class="required">*</span>
            </label>
            <div class="code-input-row">
              <input 
                v-model="form.verify_code" 
                type="text" 
                placeholder="请先点击发送验证码" 
                class="form-input code-input"
                :disabled="!codeSent || loading || success"
                maxlength="6"
              />
              <button 
                type="button" 
                class="btn-send-code"
                :disabled="loading || success || codeCountdown > 0"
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
              <span class="label-icon">🔒</span>
              新密码 <span class="required">*</span>
            </label>
            <div class="password-input-wrapper">
              <input 
                v-model="form.new_password" 
                :type="showPassword ? 'text' : 'password'" 
                placeholder="请输入新密码（至少6个字符）" 
                class="form-input password-input"
                :disabled="loading || success"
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
            <span v-if="formErrors.new_password" class="form-error">{{ formErrors.new_password }}</span>
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="label-icon">🔒</span>
              确认密码 <span class="required">*</span>
            </label>
            <div class="password-input-wrapper">
              <input 
                v-model="form.confirm_password" 
                :type="showConfirmPassword ? 'text' : 'password'" 
                placeholder="请再次输入新密码" 
                class="form-input password-input"
                :disabled="loading || success"
                @keyup.enter="handleReset"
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
            <span v-if="formErrors.confirm_password" class="form-error">{{ formErrors.confirm_password }}</span>
          </div>
          
          <button 
            v-if="!success"
            type="submit" 
            class="btn-submit"
            :disabled="loading"
          >
            <span v-if="loading" class="loading-spinner"></span>
            <span v-else>{{ loading ? '重置中...' : '重置密码' }}</span>
          </button>
          
          <div v-if="success" class="success-message">
            <div class="success-icon">✅</div>
            <p class="success-text">密码重置成功！</p>
          </div>
        </form>
        
        <div class="auth-footer">
          <router-link to="/login" class="switch-link">← 返回登录</router-link>
        </div>
        
        <div class="back-home">
          <router-link to="/" class="back-link">返回首页</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { sendCode, resetPassword } from '@/api/auth'

const router = useRouter()
const { t } = useI18n()

const form = reactive({
  username: '',
  phone: '',
  verify_code: '',
  new_password: '',
  confirm_password: ''
})

const formErrors = reactive<Record<string, string>>({
  username: '',
  phone: '',
  verify_code: '',
  new_password: '',
  confirm_password: ''
})

const showPassword = ref(false)
const showConfirmPassword = ref(false)
const loading = ref(false)
const success = ref(false)
const codeCountdown = ref(0)
const codeSent = ref(false)
let countdownTimer: number | null = null

const phoneRegex = /^1[3-9]\d{9}$/

const clearErrors = () => {
  formErrors.username = ''
  formErrors.phone = ''
  formErrors.verify_code = ''
  formErrors.new_password = ''
  formErrors.confirm_password = ''
}

const validateForm = (): boolean => {
  clearErrors()
  let valid = true
  
  if (!form.username || form.username.length < 2) {
    formErrors.username = '请输入正确的用户名'
    valid = false
  }
  
  if (!form.phone || !phoneRegex.test(form.phone)) {
    formErrors.phone = '请输入正确的11位手机号'
    valid = false
  }
  
  if (!form.verify_code || form.verify_code.length !== 6) {
    formErrors.verify_code = '请输入6位验证码'
    valid = false
  }
  
  if (!form.new_password || form.new_password.length < 6) {
    formErrors.new_password = '密码至少6个字符'
    valid = false
  }
  
  if (!form.confirm_password || form.new_password !== form.confirm_password) {
    formErrors.confirm_password = '两次密码不一致'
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
  
  if (codeCountdown.value > 0 || loading.value) {
    return
  }
  
  loading.value = true
  formErrors.phone = ''
  
  try {
    await sendCode(form.phone, 'reset')
    alert('验证码已发送！请注意查收')
    codeSent.value = true
    startCountdown()
  } catch (error) {
    console.error('Send code error:', error)
    alert('验证码发送失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const handleReset = async () => {
  if (!validateForm()) {
    return
  }
  
  loading.value = true
  
  try {
    await resetPassword({
      username: form.username,
      phone: form.phone,
      verify_code: form.verify_code,
      new_password: form.new_password
    })
    
    success.value = true
    
    setTimeout(() => {
      router.push('/login')
    }, 2000)
  } catch (error) {
    console.error('Reset password error:', error)
    alert('密码重置失败，请检查输入是否正确')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.forgot-password-page {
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
  padding: 35px;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.15);
  border: 3px solid #ffdab9;
}

.auth-header {
  text-align: center;
  margin-bottom: 25px;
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

.required {
  color: #ff6b6b;
  font-weight: bold;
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

.form-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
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

.btn-submit {
  width: 100%;
  padding: 13px;
  font-size: 1.05rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 10px;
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

.success-message {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px;
  gap: 15px;
}

.success-icon {
  font-size: 3rem;
}

.success-text {
  font-size: 1.2rem;
  color: #5c3a21;
  font-weight: bold;
  margin: 0;
}

.auth-footer {
  text-align: center;
  margin-top: 20px;
  color: #8b7355;
  font-size: 0.85rem;
}

.switch-link {
  color: #87ceeb;
  text-decoration: none;
  font-weight: 600;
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
    padding: 25px 18px;
    border-radius: 18px;
  }
  
  .auth-title {
    font-size: 1.4rem;
  }
  
  .form-input {
    padding: 11px 14px;
  }
}
</style>
