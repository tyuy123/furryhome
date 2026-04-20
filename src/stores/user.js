import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, register, getCurrentUser } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.is_admin || false)
  const username = computed(() => userInfo.value?.username || userInfo.value?.nickname || '')
  const nickname = computed(() => userInfo.value?.nickname || userInfo.value?.username || '')
  const avatar = computed(() => userInfo.value?.avatar_url || '')
  const userId = computed(() => userInfo.value?.id || null)

  const setToken = (newToken) => {
    token.value = newToken
    if (newToken) {
      localStorage.setItem('token', newToken)
    } else {
      localStorage.removeItem('token')
    }
  }

  const setUserInfo = (info) => {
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

  const loginAction = async (params) => {
    const result = await login(params)
    setToken(result.access_token)
    await fetchUserInfo()
    return result
  }

  const registerAction = async (params) => {
    const result = await register(params)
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
