import request from '@/utils/request'

export const getProducts = (params = {}) => {
  return request({
    url: '/products',
    method: 'get',
    params
  })
}

export const getFeaturedProducts = (params = {}) => {
  return request({
    url: '/products/featured',
    method: 'get',
    params
  })
}

export const getProductById = (id) => {
  return request({
    url: `/products/${id}`,
    method: 'get'
  })
}

export const getCategories = () => {
  return request({
    url: '/categories',
    method: 'get'
  })
}

export const getProductsByCategory = (categoryId, params = {}) => {
  return request({
    url: `/categories/${categoryId}/products`,
    method: 'get',
    params
  })
}
