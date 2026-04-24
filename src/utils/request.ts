import axios, { type AxiosInstance, type AxiosResponse, type InternalAxiosRequestConfig } from 'axios'
import router from '@/router'
import { useUserStore } from '@/stores/user'
import type { PaginatedResponse } from '@/types'

const service: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

service.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

interface ApiResponseData<T = unknown> {
  success?: boolean
  data?: T
  pagination?: {
    total: number
    page: number
    page_size: number
    total_pages?: number
  }
  detail?: string
  message?: string
}

service.interceptors.response.use(
  (response: AxiosResponse) => {
    const data: ApiResponseData = response.data
    
    if (data && data.success !== undefined) {
      if (data.pagination && Array.isArray(data.data)) {
        const result = Object.assign(data.data as unknown[], {
          total: data.pagination.total,
          page: data.pagination.page,
          page_size: data.pagination.page_size,
          total_pages: data.pagination.total_pages
        }) as PaginatedResponse<unknown>
        return result as unknown as AxiosResponse['data']
      }
      return data.data as AxiosResponse['data']
    }
    
    return data
  },
  (error) => {
    const { response } = error
    if (response) {
      switch (response.status) {
        case 401:
          const userStore = useUserStore()
          alert('登录已过期，请重新登录')
          userStore.logoutAction()
          router.push('/login')
          break
        case 403:
          alert('权限不足')
          break
        case 404:
          alert('请求资源不存在')
          break
        case 500:
          alert('服务器错误')
          break
        default:
          alert(response.data?.detail || response.data?.message || '请求失败')
      }
    } else {
      if (error.code === 'ECONNABORTED') {
        alert('请求超时')
      } else {
        alert('网络错误')
      }
    }
    return Promise.reject(error)
  }
)

export default service
