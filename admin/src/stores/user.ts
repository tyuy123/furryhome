import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, getCurrentUser, type LoginParams, type UserInfo } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>(localStorage.getItem('token') || '')
  const userInfo = ref<UserInfo | null>(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.is_admin || false)
  const username = computed(() => userInfo.value?.username || '')
  const avatar = computed(() => userInfo.value?.avatar_url || '')

  const setToken = (newToken: string) => {
    token.value = newToken
    if (newToken) {
      localStorage.setItem('token', newToken)
    } else {
      localStorage.removeItem('token')
    }
  }

  const setUserInfo = (info: UserInfo | null) => {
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
        userInfo.value = JSON.parse(stored)
      } catch {
        userInfo.value = null
      }
    }
  }

  const loginAction = async (params: LoginParams) => {
    const result = await login(params)
    setToken(result.access_token)
    await fetchUserInfo()
    return result
  }

  const fetchUserInfo = async () => {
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
    avatar,
    setToken,
    setUserInfo,
    initUserInfo,
    loginAction,
    fetchUserInfo,
    logoutAction
  }
})
