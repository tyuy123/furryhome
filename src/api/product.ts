import request from '@/utils/request'
import type { Product, ProductParams } from '@/types'

interface Category {
  id: number
  name: string
  description?: string
}

export const getProducts = (params: ProductParams = {}): Promise<Product[]> => {
  return request({
    url: '/products',
    method: 'get',
    params
  })
}

export const getFeaturedProducts = (params: ProductParams = {}): Promise<Product[]> => {
  return request({
    url: '/products/featured',
    method: 'get',
    params
  })
}

export const getProductById = (id: number | string): Promise<Product> => {
  return request({
    url: `/products/${id}`,
    method: 'get'
  })
}

export const getCategories = (): Promise<Category[]> => {
  return request({
    url: '/categories',
    method: 'get'
  })
}

interface CategoryProductsParams {
  skip?: number
  limit?: number
}

export const getProductsByCategory = (categoryId: number | string, params: CategoryProductsParams = {}): Promise<Product[]> => {
  return request({
    url: `/categories/${categoryId}/products`,
    method: 'get',
    params
  })
}
