<template>
  <div class="auth-page">
    <div class="auth-container">
      <div class="auth-left">
        <div class="auth-illustration">
          <img 
            src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=group%20of%20cute%20puppies%20and%20kittens%20playing%20together%20in%20sunny%20garden%20happy%20pet%20friends%20illustration&image_size=portrait_4_3" 
            alt="可爱的宠物们" 
            class="illustration-img" 
          />
        </div>
        <div class="auth-welcome">
          <h2>加入我们！</h2>
          <p>创建账户，与全世界的宠物爱好者分享你的毛孩子</p>
          <div class="decoration-hearts">
            <span class="heart">❤️</span>
            <span class="heart">❤️</span>
            <span class="heart">❤️</span>
          </div>
        </div>
      </div>
      
      <div class="auth-right">
        <div class="auth-card">
          <div class="auth-header">
            <div class="logo-small">
              <img src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20cartoon%20icon%20circle%20logo&image_size=square" alt="Logo" class="logo-img" />
            </div>
            <h1 class="auth-title">注册</h1>
            <p class="auth-subtitle">创建你的毛茸茸的家账户</p>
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
                placeholder="请输入用户名（2-50字符）" 
                class="form-input"
                :disabled="loading"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">
                <span class="label-icon">📧</span>
                邮箱
              </label>
              <input 
                v-model="form.email" 
                type="email" 
                placeholder="请输入邮箱地址" 
                class="form-input"
                :disabled="loading"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">
                <span class="label-icon">🏷️</span>
                昵称（选填）
              </label>
              <input 
                v-model="form.nickname" 
                type="text" 
                placeholder="请输入昵称" 
                class="form-input"
                :disabled="loading"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">
                <span class="label-icon">🔒</span>
                密码
              </label>
              <div class="password-input-wrapper">
                <input 
                  v-model="form.password" 
                  :type="showPassword ? 'text' : 'password'" 
                  placeholder="请输入密码（至少6位）" 
                  class="form-input password-input"
                  :disabled="loading"
                />
                <button 
                  type="button" 
                  class="password-toggle"
                  @click="showPassword = !showPassword"
                >
                  {{ showPassword ? '🙈' : '👁️' }}
                </button>
              </div>
            </div>
            
            <div class="form-group">
              <label class="form-label">
                <span class="label-icon">🔒</span>
                确认密码
              </label>
              <div class="password-input-wrapper">
                <input 
                  v-model="form.confirmPassword" 
                  :type="showConfirmPassword ? 'text' : 'password'" 
                  placeholder="请再次输入密码" 
                  class="form-input password-input"
                  :disabled="loading"
                  @keyup.enter="handleRegister"
                />
                <button 
                  type="button" 
                  class="password-toggle"
                  @click="showConfirmPassword = !showConfirmPassword"
                >
                  {{ showConfirmPassword ? '🙈' : '👁️' }}
                </button>
              </div>
            </div>
            
            <div class="form-agreement">
              <label class="agreement-label">
                <input type="checkbox" v-model="form.agreed" :disabled="loading" />
                <span>我已阅读并同意 <a href="#" class="link-text">用户协议</a> 和 <a href="#" class="link-text">隐私政策</a></span>
              </label>
            </div>
            
            <button 
              type="submit" 
              class="btn-submit"
              :disabled="loading"
            >
              <span v-if="loading" class="loading-spinner"></span>
              <span v-else>{{ loading ? '注册中...' : '注册' }}</span>
            </button>
          </form>
          
          <div class="divider">
            <span class="divider-text">或</span>
          </div>
          
          <div class="social-login">
            <button class="social-btn">
              <span class="social-icon">🐶</span>
              <span>微信注册</span>
            </button>
            <button class="social-btn">
              <span class="social-icon">🐱</span>
              <span>QQ注册</span>
            </button>
          </div>
          
          <div class="auth-footer">
            <span>已有账户？</span>
            <a href="#" class="switch-link" @click.prevent="$emit('switchToLogin')">立即登录</a>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const emit = defineEmits(['switchToLogin', 'registerSuccess'])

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
    alert('请填写所有必填字段')
    return
  }
  
  if (form.username.length < 2 || form.username.length > 50) {
    alert('用户名长度应为2-50字符')
    return
  }
  
  if (!form.email.includes('@')) {
    alert('请输入有效的邮箱地址')
    return
  }
  
  if (form.password.length < 6) {
    alert('密码长度至少为6位')
    return
  }
  
  if (form.password !== form.confirmPassword) {
    alert('两次输入的密码不一致')
    return
  }
  
  if (!form.agreed) {
    alert('请先阅读并同意用户协议和隐私政策')
    return
  }
  
  loading.value = true
  
  try {
    const response = await fetch('/api/auth/register', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        username: form.username,
        email: form.email,
        password: form.password,
        nickname: form.nickname || undefined
      })
    })
    
    if (response.ok) {
      const data = await response.json()
      alert('注册成功！请登录')
      emit('registerSuccess', { username: form.username })
    } else {
      const error = await response.json().catch(() => ({}))
      alert(error.detail || '注册失败，请检查输入信息')
    }
  } catch (error) {
    console.error('Register error:', error)
    alert('网络错误，请稍后重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  background-color: #fff8e6;
  background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><text x="10" y="40" font-size="30" opacity="0.05">🐾</text><text x="60" y="80" font-size="20" opacity="0.05">🐾</text></svg>');
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}

.auth-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0;
  max-width: 1100px;
  width: 100%;
  background: #fffaf0;
  border-radius: 30px;
  overflow: hidden;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.auth-left {
  background: linear-gradient(135deg, #ffdab9 0%, #ffcba4 100%);
  padding: 40px 35px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 30px;
}

.auth-illustration {
  width: 100%;
  max-width: 320px;
  border-radius: 25px;
  overflow: hidden;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.illustration-img {
  width: 100%;
  height: auto;
  display: block;
}

.auth-welcome {
  text-align: center;
}

.auth-welcome h2 {
  font-size: 1.8rem;
  color: #5c3a21;
  margin-bottom: 12px;
  font-weight: bold;
}

.auth-welcome p {
  font-size: 1rem;
  color: #8b7355;
  line-height: 1.6;
}

.decoration-hearts {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-top: 20px;
}

.heart {
  font-size: 1.5rem;
  opacity: 0.7;
  animation: heartbeat 1.5s ease-in-out infinite;
}

.heart:nth-child(2) {
  animation-delay: 0.2s;
}

.heart:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes heartbeat {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.15); }
}

.auth-right {
  padding: 35px 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow-y: auto;
  max-height: 100vh;
}

.auth-card {
  width: 100%;
  max-width: 380px;
}

.auth-header {
  text-align: center;
  margin-bottom: 25px;
}

.logo-small {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background-color: #ffe4b5;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  margin: 0 auto 15px;
  border: 3px solid #d2691e;
}

.logo-small .logo-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.auth-title {
  font-size: 1.7rem;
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
  padding: 12px 18px;
  font-size: 0.95rem;
  border: 2px solid #f5deb3;
  border-radius: 12px;
  background-color: #fffaf0;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
}

.form-input::placeholder {
  color: #a0826d;
}

.form-input:focus {
  border-color: #ffdab9;
  background-color: #fff;
  box-shadow: 0 0 0 4px rgba(255, 218, 185, 0.3);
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

.form-agreement {
  margin-top: 5px;
}

.agreement-label {
  display: flex;
  align-items: flex-start;
  gap: 8px;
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
  padding: 14px;
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #ffdab9 0%, #ffcba4 100%);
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
  box-shadow: 0 6px 20px rgba(255, 218, 185, 0.5);
}

.btn-submit:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.loading-spinner {
  width: 18px;
  height: 18px;
  border: 3px solid rgba(92, 58, 33, 0.3);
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
  margin: 22px 0;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background-color: #f5deb3;
}

.divider-text {
  padding: 0 18px;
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
  color: #ff6b6b;
  text-decoration: none;
  font-weight: 600;
  margin-left: 4px;
  transition: color 0.3s ease;
}

.switch-link:hover {
  color: #e55555;
}

@media (max-width: 900px) {
  .auth-container {
    grid-template-columns: 1fr;
  }
  
  .auth-left {
    display: none;
  }
  
  .auth-right {
    padding: 30px 25px;
  }
}

@media (max-width: 480px) {
  .auth-page {
    padding: 15px 10px;
  }
  
  .auth-right {
    padding: 25px 15px;
  }
  
  .auth-title {
    font-size: 1.5rem;
  }
  
  .social-login {
    flex-direction: column;
  }
  
  .social-btn {
    justify-content: center;
  }
}
</style>
