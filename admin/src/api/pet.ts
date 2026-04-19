import request from '@/utils/request'

export interface UserPublic {
  id: number
  username: string
  nickname?: string
  avatar_url?: string
}

export interface Pet {
  id: number
  name: string
  image_url: string
  description?: string
  owner_id: number
  likes_count: number
  comments_count: number
  is_featured: number
  created_at: string
  updated_at: string
  owner?: UserPublic
}

export interface PetListParams {
  page?: number
  limit?: number
  is_featured?: number
  owner_id?: number
}

export interface CreatePetParams {
  name: string
  image_url: string
  description?: string
  is_featured?: number
}

export interface UpdatePetParams {
  name?: string
  image_url?: string
  description?: string
  is_featured?: number
}

export const getPetList = (params?: PetListParams) => {
  return request<Pet[]>({
    url: '/pets',
    method: 'get',
    params
  })
}

export const getFeaturedPets = (limit: number = 4) => {
  return request<Pet[]>({
    url: '/pets/featured',
    method: 'get',
    params: { limit }
  })
}

export const getPetById = (id: number) => {
  return request<Pet>({
    url: `/pets/${id}`,
    method: 'get'
  })
}

export const createPet = (data: CreatePetParams) => {
  return request<Pet>({
    url: '/pets',
    method: 'post',
    data
  })
}

export const updatePet = (id: number, data: UpdatePetParams) => {
  return request<Pet>({
    url: `/pets/${id}`,
    method: 'put',
    data
  })
}

export const deletePet = (id: number) => {
  return request({
    url: `/pets/${id}`,
    method: 'delete'
  })
}

export const toggleFeatured = (id: number) => {
  return request<{ is_featured: number; message: string }>({
    url: `/pets/${id}/feature`,
    method: 'post'
  })
}
