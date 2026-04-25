import request from '@/utils/request'

export interface LoginParams {
  username: string
  password: string
}

export interface LoginWithCaptchaParams {
  username: string
  password: string
  captcha_id: string
  captcha_code: string
}

export interface LoginResult {
  access_token: string
  token_type: string
}

export interface CaptchaResponse {
  captcha_id: string
  image_data: string
}

export interface UserInfo {
  id: number
  username: string
  email: string
  nickname?: string
  avatar_url?: string
  bio?: string
  is_active: boolean
  is_admin: boolean
  created_at: string
  updated_at: string
}

export interface RegisterParams {
  username: string
  email: string
  password: string
  nickname?: string
  avatar_url?: string
  bio?: string
}

export const login = (data: LoginParams) => {
  const formData = new URLSearchParams()
  formData.append('username', data.username)
  formData.append('password', data.password)
  
  return request<LoginResult>({
    url: '/auth/login',
    method: 'post',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded'
    },
    data: formData
  })
}

export const loginWithCaptcha = (data: LoginWithCaptchaParams) => {
  return request<LoginResult>({
    url: '/auth/login-captcha',
    method: 'post',
    data
  })
}

export const getCaptcha = (purpose: 'login' | 'register' | 'admin' = 'admin') => {
  return request<CaptchaResponse>({
    url: '/captcha/generate',
    method: 'get',
    params: { purpose }
  })
}

export const register = (data: RegisterParams) => {
  return request<UserInfo>({
    url: '/auth/register',
    method: 'post',
    data
  })
}

export const getCurrentUser = () => {
  return request<UserInfo>({
    url: '/auth/me',
    method: 'get'
  })
}
