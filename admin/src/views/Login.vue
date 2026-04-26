<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <img 
          src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20cartoon%20icon&image_size=square" 
          alt="Logo" 
          class="login-logo" 
        />
        <h1>FurryHome</h1>
        <p>后台管理系统</p>
      </div>
      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        class="login-form"
        @keyup.enter="handleLogin"
      >
        <el-form-item prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入用户名"
            prefix-icon="User"
            size="large"
          />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            prefix-icon="Lock"
            size="large"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-form-item prop="captchaCode">
          <div class="captcha-row">
            <el-input
              v-model="loginForm.captchaCode"
              placeholder="请输入验证码"
              prefix-icon="Key"
              size="large"
              maxlength="4"
              class="captcha-input"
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
        </el-form-item>
        <el-form-item>
          <el-checkbox v-model="rememberMe">记住密码</el-checkbox>
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            :loading="loading"
            class="login-btn"
            @click="handleLogin"
          >
            {{ loading ? '登录中...' : '登 录' }}
          </el-button>
        </el-form-item>
      </el-form>
      <div class="login-footer">
        <p>温馨提示：请使用管理员账号登录</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { useUserStore } from '@/stores'
import { User, Lock, Key } from '@element-plus/icons-vue'
import { loginWithCaptcha, getCaptcha } from '@/api/auth'
import type { CaptchaResponse } from '@/api/auth'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loginFormRef = ref<FormInstance>()
const loading = ref(false)
const rememberMe = ref(false)

const captchaData = reactive<CaptchaResponse>({
  captcha_id: '',
  image_data: ''
})

interface LoginForm {
  username: string
  password: string
  captchaCode: string
}

const loginForm = reactive<LoginForm>({
  username: '',
  password: '',
  captchaCode: ''
})

const loginRules: FormRules<LoginForm> = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  captchaCode: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
    { min: 4, max: 4, message: '验证码为4位', trigger: 'blur' }
  ]
}

const refreshCaptcha = async () => {
  try {
    const response = await getCaptcha('admin')
    captchaData.captcha_id = response.captcha_id
    captchaData.image_data = response.image_data
  } catch (error) {
    console.error('Failed to load captcha:', error)
    ElMessage.error('验证码加载失败，请刷新页面重试')
  }
}

onMounted(() => {
  const savedUsername = localStorage.getItem('savedUsername')
  const savedPassword = localStorage.getItem('savedPassword')
  if (savedUsername && savedPassword) {
    loginForm.username = savedUsername
    loginForm.password = savedPassword
    rememberMe.value = true
  }
  refreshCaptcha()
})

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      if (!captchaData.captcha_id) {
        ElMessage.error('验证码加载失败，请刷新页面重试')
        refreshCaptcha()
        return
      }
      
      loading.value = true
      try {
        const response = await loginWithCaptcha({
          username: loginForm.username,
          password: loginForm.password,
          captcha_id: captchaData.captcha_id,
          captcha_code: loginForm.captchaCode
        })
        
        userStore.setToken(response.access_token)
        
        if (rememberMe.value) {
          localStorage.setItem('savedUsername', loginForm.username)
          localStorage.setItem('savedPassword', loginForm.password)
        } else {
          localStorage.removeItem('savedUsername')
          localStorage.removeItem('savedPassword')
        }
        
        ElMessage.success('登录成功')
        
        const redirect = route.query.redirect as string
        router.push(redirect || '/dashboard')
      } catch (error: any) {
        const errorMsg = error.response?.data?.detail || '用户名或密码错误'
        ElMessage.error(errorMsg)
        refreshCaptcha()
        loginForm.captchaCode = ''
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped lang="css">
.login-container {
  width: 100%;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
}

.login-container::before {
  content: '';
  position: absolute;
  width: 200%;
  height: 200%;
  background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><text x="10" y="40" font-size="30" opacity="0.1">🐾</text><text x="60" y="80" font-size="20" opacity="0.1">🐾</text></svg>')
  repeat;
  animation: move 30s linear infinite;
}

@keyframes move {
  0% { transform: translate(0, 0); }
  100% { transform: translate(-50%, -50%); }
}

.login-box {
  width: 400px;
  padding: 40px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  position: relative;
  z-index: 1;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
}

.login-logo {
  width: 80px;
  height: 80px;
  border-radius: 16px;
  margin-bottom: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.login-header h1 {
  font-size: 28px;
  color: #303133;
  margin: 0 0 8px 0;
  font-weight: 600;
}

.login-header p {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.login-form {
  width: 100%;
}

.captcha-row {
  display: flex;
  gap: 12px;
  align-items: stretch;
}

.captcha-input {
  flex: 1;
}

.captcha-image {
  width: 120px;
  height: 40px;
  border-radius: 6px;
  overflow: hidden;
  cursor: pointer;
  border: 1px solid #dcdfe6;
  background-color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  flex-shrink: 0;
}

.captcha-image:hover {
  border-color: #c0c4cc;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.captcha-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.captcha-loading {
  font-size: 12px;
  color: #909399;
}

.login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  font-weight: 500;
}

.login-footer {
  text-align: center;
  margin-top: 20px;
}

.login-footer p {
  font-size: 12px;
  color: #909399;
  margin: 0;
}
</style>
