import request from '@/utils/request'

export const getPets = (params = {}) => {
  return request({
    url: '/pets',
    method: 'get',
    params
  })
}

export const getFeaturedPets = (params = {}) => {
  return request({
    url: '/pets/featured',
    method: 'get',
    params
  })
}

export const getPetById = (id) => {
  return request({
    url: `/pets/${id}`,
    method: 'get'
  })
}

export const createPet = (data) => {
  return request({
    url: '/pets',
    method: 'post',
    data
  })
}

export const likePet = (petId) => {
  return request({
    url: `/pets/${petId}/like`,
    method: 'post'
  })
}

export const unlikePet = (petId) => {
  return request({
    url: `/pets/${petId}/like`,
    method: 'delete'
  })
}

export const getPetComments = (petId, params = {}) => {
  return request({
    url: `/pets/${petId}/comments`,
    method: 'get',
    params
  })
}

export const addComment = (petId, data) => {
  return request({
    url: `/pets/${petId}/comments`,
    method: 'post',
    data
  })
}

export const uploadImage = (file) => {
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
