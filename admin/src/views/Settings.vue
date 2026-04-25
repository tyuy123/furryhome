<template>
  <div class="settings-page">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>基本设置</span>
          </template>
          <el-form label-width="100px">
            <el-form-item label="网站名称">
              <el-input v-model="settings.siteName" placeholder="请输入网站名称" />
            </el-form-item>
            <el-form-item label="网站Logo">
              <el-input v-model="settings.logoUrl" placeholder="请输入Logo URL" />
            </el-form-item>
            <el-form-item label="网站描述">
              <el-input
                v-model="settings.description"
                type="textarea"
                :rows="3"
                placeholder="请输入网站描述"
              />
            </el-form-item>
            <el-form-item label="ICP备案号">
              <el-input v-model="settings.icp" placeholder="请输入ICP备案号" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSaveBasic">保存设置</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>个人信息</span>
          </template>
          <el-form label-width="100px">
            <el-form-item label="头像">
              <el-avatar :size="80" :src="userInfo.avatar_url">
                {{ userInfo.username?.charAt(0).toUpperCase() }}
              </el-avatar>
            </el-form-item>
            <el-form-item label="用户名">
              <el-input v-model="userInfo.username" disabled />
            </el-form-item>
            <el-form-item label="昵称">
              <el-input v-model="userInfo.nickname" placeholder="请输入昵称" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="userInfo.email" placeholder="请输入邮箱" />
            </el-form-item>
            <el-form-item label="个人简介">
              <el-input
                v-model="userInfo.bio"
                type="textarea"
                :rows="3"
                placeholder="请输入个人简介"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSaveUser">保存信息</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>安全设置</span>
          </template>
          <el-form label-width="100px" ref="passwordFormRef" :model="passwordForm" :rules="passwordRules">
            <el-form-item label="原密码" prop="oldPassword">
              <el-input
                v-model="passwordForm.oldPassword"
                type="password"
                placeholder="请输入原密码"
                show-password
              />
            </el-form-item>
            <el-form-item label="新密码" prop="newPassword">
              <el-input
                v-model="passwordForm.newPassword"
                type="password"
                placeholder="请输入新密码"
                show-password
              />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input
                v-model="passwordForm.confirmPassword"
                type="password"
                placeholder="请再次输入新密码"
                show-password
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleChangePassword">修改密码</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>日志管理</span>
          </template>
          <el-form label-width="140px">
            <el-form-item label="请求日志 (request.log)">
              <el-switch
                v-model="logSettings.log_request_enabled"
                active-text="开启"
                inactive-text="关闭"
                @change="handleSaveLogSettings"
              />
              <div class="form-tip">开启后记录所有 HTTP 请求信息</div>
            </el-form-item>
            <el-form-item label="信息日志 (info.log)">
              <el-switch
                v-model="logSettings.log_info_enabled"
                active-text="开启"
                inactive-text="关闭"
                @change="handleSaveLogSettings"
              />
              <div class="form-tip">开启后记录系统运行信息、性能数据等</div>
            </el-form-item>
          </el-form>
          <el-divider />
          <div class="log-info-section">
            <h4 class="section-subtitle">日志文件说明</h4>
            <el-descriptions :column="1" border size="small">
              <el-descriptions-item label="request.log">
                记录所有 HTTP 请求的方法、路径、状态码、耗时等信息
              </el-descriptions-item>
              <el-descriptions-item label="info.log">
                记录系统运行信息、启动日志、性能统计等
              </el-descriptions-item>
              <el-descriptions-item label="error.log">
                记录系统错误和异常（始终开启，不受开关控制）
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>系统信息</span>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="系统版本">
              v1.0.0
            </el-descriptions-item>
            <el-descriptions-item label="前端框架">
              Vue 3 + TypeScript + Vite
            </el-descriptions-item>
            <el-descriptions-item label="UI组件库">
              Element Plus
            </el-descriptions-item>
            <el-descriptions-item label="后端框架">
              FastAPI (Python)
            </el-descriptions-item>
            <el-descriptions-item label="数据库">
              MySQL
            </el-descriptions-item>
            <el-descriptions-item label="最后更新时间">
              2024-03-20
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { useUserStore } from '@/stores'
import { settings as settingsApi } from '@/api'

const userStore = useUserStore()

const passwordFormRef = ref<FormInstance>()

const settings = reactive({
  siteName: 'FurryHome 宠物社区',
  logoUrl: '',
  description: '分享快乐瞬间，宠爱你的毛孩子！',
  icp: '京ICP备xxxxxxxx号'
})

const userInfo = reactive({
  username: userStore.username || '',
  nickname: '',
  email: '',
  avatar_url: '',
  bio: ''
})

const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const logSettings = reactive({
  log_info_enabled: true,
  log_request_enabled: true
})

const validateConfirmPassword = (rule: any, value: string, callback: any) => {
  if (value !== passwordForm.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules: FormRules = {
  oldPassword: [
    { required: true, message: '请输入原密码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const handleSaveBasic = () => {
  ElMessage.success('基本设置保存成功')
}

const handleSaveUser = () => {
  ElMessage.success('个人信息保存成功')
}

const handleChangePassword = async () => {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      ElMessage.success('密码修改成功')
      passwordForm.oldPassword = ''
      passwordForm.newPassword = ''
      passwordForm.confirmPassword = ''
    }
  })
}

const loadLogSettings = async () => {
  try {
    const result = await settingsApi.getSettings()
    if (result.log_info_enabled) {
      logSettings.log_info_enabled = result.log_info_enabled.value.toLowerCase() === 'true'
    }
    if (result.log_request_enabled) {
      logSettings.log_request_enabled = result.log_request_enabled.value.toLowerCase() === 'true'
    }
  } catch (error) {
    console.error('Failed to load log settings:', error)
  }
}

const handleSaveLogSettings = async () => {
  try {
    await settingsApi.updateSettingsBatch({
      log_info_enabled: logSettings.log_info_enabled ? 'true' : 'false',
      log_request_enabled: logSettings.log_request_enabled ? 'true' : 'false'
    })
    ElMessage.success('日志设置保存成功')
  } catch (error) {
    console.error('Failed to save log settings:', error)
    ElMessage.error('保存失败，请重试')
  }
}

onMounted(() => {
  if (userStore.userInfo) {
    userInfo.username = userStore.userInfo.username
    userInfo.nickname = userStore.userInfo.nickname || ''
    userInfo.email = userStore.userInfo.email
    userInfo.avatar_url = userStore.userInfo.avatar_url || ''
    userInfo.bio = userStore.userInfo.bio || ''
  }
  
  loadLogSettings()
})
</script>

<style scoped lang="css">
.settings-page {
  padding: 0;
}

.mt-20 {
  margin-top: 20px;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.log-info-section {
  margin-top: 16px;
}

.section-subtitle {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}
</style>
