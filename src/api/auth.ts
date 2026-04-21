import request from '@/utils/request'
import type { LoginParams, RegisterParams, LoginResponse, User } from '@/types'

export const login = (data: LoginParams): Promise<LoginResponse> => {
  const formData = new URLSearchParams()
  formData.append('username', data.username)
  formData.append('password', data.password)
  
  return request({
    url: '/auth/login',
    method: 'post',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded'
    },
    data: formData
  })
}

export const register = (data: RegisterParams): Promise<{ message: string }> => {
  return request({
    url: '/auth/register',
    method: 'post',
    data
  })
}

export const getCurrentUser = (): Promise<User> => {
  return request({
    url: '/auth/me',
    method: 'get'
  })
}
