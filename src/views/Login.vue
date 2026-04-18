<template>
  <div class="auth-page">
    <div class="auth-container">
      <div class="auth-left">
        <div class="auth-illustration">
          <img 
            src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20golden%20retriever%20puppy%20and%20fluffy%20orange%20cat%20sitting%20together%20on%20soft%20pillow%20warm%20cozy%20pet%20illustration&image_size=portrait_4_3" 
            alt="可爱的宠物" 
            class="illustration-img" 
          />
        </div>
        <div class="auth-welcome">
          <h2>欢迎回来！</h2>
          <p>分享快乐瞬间，宠爱你的毛孩子</p>
          <div class="decoration-paws">
            <span class="paw">🐾</span>
            <span class="paw">🐾</span>
            <span class="paw">🐾</span>
          </div>
        </div>
      </div>
      
      <div class="auth-right">
        <div class="auth-card">
          <div class="auth-header">
            <div class="logo-small">
              <img src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20cartoon%20icon%20circle%20logo&image_size=square" alt="Logo" class="logo-img" />
            </div>
            <h1 class="auth-title">登录</h1>
            <p class="auth-subtitle">登录你的毛茸茸的家账户</p>
          </div>
          
          <form @submit.prevent="handleLogin" class="auth-form">
            <div class="form-group">
              <label class="form-label">
                <span class="label-icon">👤</span>
                用户名
              </label>
              <input 
                v-model="form.username" 
                type="text" 
                placeholder="请输入用户名" 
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
                  placeholder="请输入密码" 
                  class="form-input password-input"
                  :disabled="loading"
                  @keyup.enter="handleLogin"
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
            
            <div class="form-options">
              <label class="remember-me">
                <input type="checkbox" v-model="form.remember" />
                <span>记住我</span>
              </label>
              <a href="#" class="forgot-password">忘记密码？</a>
            </div>
            
            <button 
              type="submit" 
              class="btn-submit"
              :disabled="loading"
            >
              <span v-if="loading" class="loading-spinner"></span>
              <span v-else>{{ loading ? '登录中...' : '登录' }}</span>
            </button>
          </form>
          
          <div class="divider">
            <span class="divider-text">或</span>
          </div>
          
          <div class="social-login">
            <button class="social-btn">
              <span class="social-icon">🐶</span>
              <span>微信登录</span>
            </button>
            <button class="social-btn">
              <span class="social-icon">🐱</span>
              <span>QQ登录</span>
            </button>
          </div>
          
          <div class="auth-footer">
            <span>还没有账户？</span>
            <a href="#" class="switch-link" @click.prevent="$emit('switchToRegister')">立即注册</a>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const emit = defineEmits(['switchToRegister', 'loginSuccess'])

const form = reactive({
  username: '',
  password: '',
  remember: false
})

const showPassword = ref(false)
const loading = ref(false)

const handleLogin = async () => {
  if (!form.username || !form.password) {
    alert('请输入用户名和密码')
    return
  }
  
  loading.value = true
  
  try {
    const response = await fetch('/api/auth/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      },
      body: new URLSearchParams({
        username: form.username,
        password: form.password
      })
    })
    
    if (response.ok) {
      const data = await response.json()
      localStorage.setItem('token', data.access_token)
      localStorage.setItem('username', form.username)
      emit('loginSuccess', { username: form.username, token: data.access_token })
    } else {
      const error = await response.json().catch(() => ({}))
      alert(error.detail || '登录失败，请检查用户名和密码')
    }
  } catch (error) {
    console.error('Login error:', error)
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
  background: linear-gradient(135deg, #ffe4b5 0%, #ffdab9 100%);
  padding: 50px 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 40px;
}

.auth-illustration {
  width: 100%;
  max-width: 350px;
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
  font-size: 2rem;
  color: #5c3a21;
  margin-bottom: 15px;
  font-weight: bold;
}

.auth-welcome p {
  font-size: 1.1rem;
  color: #8b7355;
  line-height: 1.6;
}

.decoration-paws {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-top: 25px;
}

.paw {
  font-size: 1.8rem;
  opacity: 0.6;
  animation: pawBounce 2s ease-in-out infinite;
}

.paw:nth-child(2) {
  animation-delay: 0.3s;
}

.paw:nth-child(3) {
  animation-delay: 0.6s;
}

@keyframes pawBounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

.auth-right {
  padding: 50px 60px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.auth-card {
  width: 100%;
  max-width: 380px;
}

.auth-header {
  text-align: center;
  margin-bottom: 35px;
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
  margin: 0 auto 20px;
  border: 3px solid #d2691e;
}

.logo-small .logo-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.auth-title {
  font-size: 2rem;
  color: #5c3a21;
  margin-bottom: 10px;
  font-weight: bold;
}

.auth-subtitle {
  font-size: 1rem;
  color: #8b7355;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 1rem;
  color: #5c3a21;
  font-weight: 600;
}

.label-icon {
  font-size: 1.2rem;
}

.form-input {
  width: 100%;
  padding: 15px 20px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 15px;
  background-color: #fffaf0;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
}

.form-input::placeholder {
  color: #a0826d;
}

.form-input:focus {
  border-color: #add8e6;
  background-color: #fff;
  box-shadow: 0 0 0 4px rgba(173, 216, 230, 0.3);
}

.password-input-wrapper {
  position: relative;
}

.password-input {
  padding-right: 60px;
}

.password-toggle {
  position: absolute;
  right: 15px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  font-size: 1.3rem;
  cursor: pointer;
  padding: 5px;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.remember-me {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #5c3a21;
  font-size: 0.95rem;
}

.remember-me input[type="checkbox"] {
  width: 18px;
  height: 18px;
  accent-color: #87ceeb;
}

.forgot-password {
  color: #87ceeb;
  text-decoration: none;
  font-size: 0.95rem;
  transition: color 0.3s ease;
}

.forgot-password:hover {
  color: #4682b4;
}

.btn-submit {
  width: 100%;
  padding: 16px;
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
}

.btn-submit:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(135, 206, 235, 0.4);
}

.btn-submit:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.loading-spinner {
  width: 20px;
  height: 20px;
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
  margin: 30px 0;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background-color: #f5deb3;
}

.divider-text {
  padding: 0 20px;
  color: #a0826d;
  font-size: 0.95rem;
}

.social-login {
  display: flex;
  gap: 15px;
  justify-content: center;
}

.social-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 25px;
  background-color: #fffaf0;
  border: 2px solid #f5deb3;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #5c3a21;
  font-size: 0.95rem;
}

.social-btn:hover {
  background-color: #ffe4b5;
  transform: translateY(-2px);
}

.social-icon {
  font-size: 1.3rem;
}

.auth-footer {
  text-align: center;
  margin-top: 30px;
  color: #8b7355;
  font-size: 0.95rem;
}

.switch-link {
  color: #87ceeb;
  text-decoration: none;
  font-weight: 600;
  margin-left: 5px;
  transition: color 0.3s ease;
}

.switch-link:hover {
  color: #4682b4;
}

@media (max-width: 900px) {
  .auth-container {
    grid-template-columns: 1fr;
  }
  
  .auth-left {
    display: none;
  }
  
  .auth-right {
    padding: 40px 30px;
  }
}

@media (max-width: 480px) {
  .auth-page {
    padding: 20px 10px;
  }
  
  .auth-right {
    padding: 30px 20px;
  }
  
  .auth-title {
    font-size: 1.6rem;
  }
  
  .form-options {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .social-login {
    flex-direction: column;
  }
  
  .social-btn {
    justify-content: center;
  }
}
</style>
