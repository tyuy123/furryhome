import request from '@/utils/request'

export interface User {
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

export interface UserListParams {
  page?: number
  limit?: number
  keyword?: string
}

export interface UserListResult {
  total: number
  items: User[]
  page: number
  limit: number
}

export interface UpdateUserParams {
  nickname?: string
  avatar_url?: string
  bio?: string
  email?: string
  is_active?: boolean
}

export const getUserList = (params?: UserListParams) => {
  const queryParams: any = {}
  if (params?.limit !== undefined) {
    queryParams.limit = params.limit
  }
  if (params?.page !== undefined && params?.limit !== undefined) {
    queryParams.skip = (params.page - 1) * params.limit
  }
  if (params?.keyword) {
    queryParams.keyword = params.keyword
  }
  
  return request<User[]>({
    url: '/users',
    method: 'get',
    params: queryParams
  })
}

export const getUserById = (id: number) => {
  return request<User>({
    url: `/users/${id}`,
    method: 'get'
  })
}

export const updateUser = (id: number, data: UpdateUserParams) => {
  return request<User>({
    url: `/users/${id}`,
    method: 'put',
    data
  })
}

export const deleteUser = (id: number) => {
  return request({
    url: `/users/${id}`,
    method: 'delete'
  })
}

export const toggleUserActive = (id: number) => {
  return request({
    url: `/users/${id}/toggle-active`,
    method: 'post'
  })
}
