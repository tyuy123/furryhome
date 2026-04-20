import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse, InternalAxiosRequestConfig } from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'
import { useUserStore } from '@/stores/user'  // 添加这行

const service: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

service.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const userStore = useUserStore()  // 使用 userStore
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

service.interceptors.response.use(
  (response: AxiosResponse) => {
    const { data } = response
    
    if (data && data.success !== undefined) {
      if (data.pagination && Array.isArray(data.data)) {
        const result = data.data as any[]
        ;(result as any).total = data.pagination.total
        ;(result as any).page = data.pagination.page
        ;(result as any).page_size = data.pagination.page_size
        ;(result as any).total_pages = data.pagination.total_pages
        return result
      }
      return data.data
    }
    
    return data
  },
  (error) => {
    const { response } = error
    if (response) {
      switch (response.status) {
        case 401:
          const userStore = useUserStore()  // 使用 userStore
          ElMessage.error('登录已过期，请重新登录')
          userStore.logoutAction()  // 使用 logoutAction 而不是直接操作 localStorage
          router.push('/login')
          break
        case 403:
          ElMessage.error('权限不足')
          break
        case 404:
          ElMessage.error('请求资源不存在')
          break
        case 500:
          ElMessage.error('服务器错误')
          break
        default:
          ElMessage.error(response.data?.detail || '请求失败')
      }
    } else {
      if (error.code === 'ECONNABORTED') {
        ElMessage.error('请求超时')
      } else {
        ElMessage.error('网络错误')
      }
    }
    return Promise.reject(error)
  }
)

export default service
