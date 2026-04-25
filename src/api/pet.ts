import request from '@/utils/request'
import type { Pet, PetComment, LikeResponse, PetParams, PetCommentParams, CommentLikeResponse } from '@/types'

export const getPets = (params: PetParams = {}): Promise<Pet[]> => {
  return request({
    url: '/pets',
    method: 'get',
    params
  })
}

export const getFeaturedPets = (params: PetParams = {}): Promise<Pet[]> => {
  return request({
    url: '/pets/featured',
    method: 'get',
    params
  })
}

export const getPetById = (id: number | string): Promise<Pet> => {
  return request({
    url: `/pets/${id}`,
    method: 'get'
  })
}

export const createPet = (data: { name: string; description: string; image_url?: string }): Promise<Pet> => {
  return request({
    url: '/pets',
    method: 'post',
    data
  })
}

export const likePet = (petId: number | string): Promise<LikeResponse> => {
  return request({
    url: `/pets/${petId}/like`,
    method: 'post'
  })
}

export const unlikePet = (petId: number | string): Promise<LikeResponse> => {
  return request({
    url: `/pets/${petId}/like`,
    method: 'delete'
  })
}

interface GetPetCommentsParams {
  skip?: number
  limit?: number
}

export const getPetComments = (petId: number | string, params: GetPetCommentsParams = {}): Promise<PetComment[]> => {
  return request({
    url: `/pets/${petId}/comments`,
    method: 'get',
    params
  })
}

export const addComment = (petId: number | string, data: PetCommentParams): Promise<PetComment> => {
  return request({
    url: `/pets/${petId}/comments`,
    method: 'post',
    data
  })
}

export const uploadImage = (file: File): Promise<{ url: string }> => {
  const formData = new FormData()
  formData.append('file', file)
  
  return request({
    url: '/upload/image',
    method: 'post',
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    data: formData
  })
}

export const deletePetComment = (commentId: number | string): Promise<void> => {
  return request({
    url: `/pets/comments/${commentId}`,
    method: 'delete'
  })
}

export const likePetComment = (commentId: number | string): Promise<CommentLikeResponse> => {
  return request({
    url: `/pets/comments/${commentId}/like`,
    method: 'post'
  })
}

export const dislikePetComment = (commentId: number | string): Promise<CommentLikeResponse> => {
  return request({
    url: `/pets/comments/${commentId}/dislike`,
    method: 'post'
  })
}
