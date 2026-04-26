import request from '@/utils/request'
import type {
  LoginParams,
  RegisterParams,
  LoginResponse,
  User,
  UserUpdateParams,
  Pet,
  Video,
  UserPublicProfile,
  FollowUser,
  ActivityItem,
  FollowResponse,
  FollowStatus,
  CaptchaResponse,
  LoginWithCaptchaParams,
  RegisterWithCaptchaParams
} from '@/types'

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

export const loginWithCaptcha = (data: LoginWithCaptchaParams): Promise<LoginResponse> => {
  return request({
    url: '/auth/login-captcha',
    method: 'post',
    data
  })
}

export const getCaptcha = (purpose: 'login' | 'register' | 'admin' = 'login'): Promise<CaptchaResponse> => {
  return request({
    url: '/captcha/generate',
    method: 'get',
    params: { purpose }
  })
}

export const register = (data: RegisterParams): Promise<{ message: string }> => {
  return request({
    url: '/auth/register',
    method: 'post',
    data
  })
}

export const sendCode = (
  phone: string, 
  purpose: 'register' | 'reset' = 'register',
  captchaId?: string,
  captchaCode?: string
): Promise<{
  phone: string
  purpose: string
  message: string
}> => {
  const formData = new URLSearchParams()
  formData.append('phone', phone)
  formData.append('purpose', purpose)
  if (captchaId && captchaCode) {
    formData.append('captcha_id', captchaId)
    formData.append('captcha_code', captchaCode)
  }
  
  return request({
    url: '/auth/send-code',
    method: 'post',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded'
    },
    data: formData
  })
}

export const phoneRegister = (data: {
  username: string
  phone: string
  verify_code: string
  password: string
  email?: string
  nickname?: string
  captcha_id?: string
  captcha_code?: string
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

export const getUserPublicProfile = (userId: number): Promise<UserPublicProfile> => {
  return request({
    url: `/auth/users/${userId}/info`,
    method: 'post'
  })
}

export const followUser = (userId: number): Promise<FollowResponse> => {
  return request({
    url: `/auth/users/${userId}/follow`,
    method: 'post'
  })
}

export const unfollowUser = (userId: number): Promise<FollowResponse> => {
  return request({
    url: `/auth/users/${userId}/unfollow`,
    method: 'post'
  })
}

export const getFollowStatus = (userId: number): Promise<FollowStatus> => {
  return request({
    url: `/auth/users/${userId}/follow-status`,
    method: 'get'
  })
}

export const getMyFollowing = (params?: {
  skip?: number
  limit?: number
}): Promise<{ data: FollowUser[]; total: number; page: number; page_size: number }> => {
  return request({
    url: '/auth/me/following',
    method: 'get',
    params
  })
}

export const getMyFollowers = (params?: {
  skip?: number
  limit?: number
}): Promise<{ data: FollowUser[]; total: number; page: number; page_size: number }> => {
  return request({
    url: '/auth/me/followers',
    method: 'get',
    params
  })
}

export const getUserFollowing = (
  userId: number,
  params?: { skip?: number; limit?: number }
): Promise<{ data: FollowUser[]; total: number; page: number; page_size: number }> => {
  return request({
    url: `/auth/users/${userId}/following`,
    method: 'get',
    params
  })
}

export const getUserFollowers = (
  userId: number,
  params?: { skip?: number; limit?: number }
): Promise<{ data: FollowUser[]; total: number; page: number; page_size: number }> => {
  return request({
    url: `/auth/users/${userId}/followers`,
    method: 'get',
    params
  })
}

export const getUserActivities = (
  userId: number,
  params?: { skip?: number; limit?: number }
): Promise<ActivityItem[]> => {
  return request({
    url: `/auth/users/${userId}/activities`,
    method: 'get',
    params
  })
}

export const getFollowingActivities = (params?: {
  skip?: number
  limit?: number
}): Promise<ActivityItem[]> => {
  return request({
    url: '/auth/me/following/activities',
    method: 'get',
    params
  })
}

export const updateBackground = (backgroundUrl: string): Promise<User> => {
  return request({
    url: '/auth/me/background',
    method: 'post',
    params: { background_url: backgroundUrl }
  })
}
