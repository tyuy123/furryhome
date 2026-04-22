import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, register, getCurrentUser } from '@/api/auth'
import type { User, LoginParams, RegisterParams, LoginResponse } from '@/types'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>(localStorage.getItem('token') || '')
  const userInfo = ref<User | null>(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.is_admin || false)
  const username = computed(() => userInfo.value?.username || userInfo.value?.nickname || '')
  const nickname = computed(() => userInfo.value?.nickname || userInfo.value?.username || '')
  const avatar = computed(() => userInfo.value?.avatar_url || '')
  const userId = computed(() => userInfo.value?.id || null)

  const setToken = (newToken: string) => {
    token.value = newToken
    if (newToken) {
      localStorage.setItem('token', newToken)
    } else {
      localStorage.removeItem('token')
    }
  }

  const setUserInfo = (info: User | null) => {
    userInfo.value = info
    if (info) {
      localStorage.setItem('userInfo', JSON.stringify(info))
    } else {
      localStorage.removeItem('userInfo')
    }
  }

  const initUserInfo = () => {
    const stored = localStorage.getItem('userInfo')
    if (stored) {
      try {
        userInfo.value = JSON.parse(stored) as User
      } catch {
        userInfo.value = null
      }
    }
  }

  const loginAction = async (params: LoginParams): Promise<LoginResponse> => {
    const result = await login(params)
    setToken(result.access_token)
    await fetchUserInfo()
    return result
  }

  const registerAction = async (params: RegisterParams): Promise<{ message: string }> => {
    const result = await register(params)
    return result
  }

  const fetchUserInfo = async (): Promise<User> => {
    try {
      const result = await getCurrentUser()
      setUserInfo(result)
      return result
    } catch (error) {
      logoutAction()
      throw error
    }
  }

  const logoutAction = () => {
    setToken('')
    setUserInfo(null)
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    username,
    nickname,
    avatar,
    userId,
    setToken,
    setUserInfo,
    initUserInfo,
    loginAction,
    registerAction,
    fetchUserInfo,
    logoutAction
  }
})
