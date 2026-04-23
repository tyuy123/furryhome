import request from '@/utils/request'
import type { LoginParams, RegisterParams, LoginResponse, User, UserUpdateParams, Pet, Video } from '@/types'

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

export const sendCode = (phone: string, purpose: 'register' | 'reset' = 'register'): Promise<{
  phone: string
  purpose: string
  message: string
}> => {
  return request({
    url: '/auth/send-code',
    method: 'post',
    data: { phone, purpose }
  })
}

export const phoneRegister = (data: {
  username: string
  phone: string
  verify_code: string
  password: string
  email?: string
  nickname?: string
}): Promise<{ message: string }> => {
  return request({
    url: '/auth/phone-register',
    method: 'post',
    data
  })
}

export const resetPassword = (data: {
  username: string
  phone: string
  verify_code: string
  new_password: string
}): Promise<{ message: string }> => {
  return request({
    url: '/auth/reset-password',
    method: 'post',
    data
  })
}

export const changePhone = (data: {
  new_phone: string
  verify_code: string
}): Promise<{ message: string }> => {
  return request({
    url: '/auth/change-phone',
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

export const updateProfile = (data: UserUpdateParams): Promise<User> => {
  return request({
    url: '/auth/me',
    method: 'put',
    data
  })
}

export const getMyPets = (params?: { skip?: number; limit?: number }): Promise<Pet[]> => {
  return request({
    url: '/auth/me/pets',
    method: 'get',
    params
  })
}

export const getMyVideos = (params?: { skip?: number; limit?: number }): Promise<Video[]> => {
  return request({
    url: '/auth/me/videos',
    method: 'get',
    params
  })
}
