import request from '@/utils/request'

export interface Category {
  id: number
  name: string
  description?: string
  created_at: string
  updated_at: string
}

export interface Product {
  id: number
  name: string
  image_url: string
  description?: string
  price: number
  original_price?: number
  stock: number
  category?: string
  is_featured: number
  is_active: number
  sales_count: number
  created_at: string
  updated_at: string
}

export interface ProductListParams {
  page?: number
  limit?: number
  is_featured?: number
  category?: string
  is_active?: number
}

export interface CreateProductParams {
  name: string
  image_url: string
  description?: string
  price: number
  original_price?: number
  stock?: number
  category?: string
  is_featured?: number
  is_active?: number
}

export interface UpdateProductParams {
  name?: string
  image_url?: string
  description?: string
  price?: number
  original_price?: number
  stock?: number
  category?: string
  is_featured?: number
  is_active?: number
}

export const getProductList = (params?: ProductListParams) => {
  return request<Product[]>({
    url: '/products',
    method: 'get',
    params
  })
}

export const getFeaturedProducts = (limit: number = 3) => {
  return request<Product[]>({
    url: '/products/featured',
    method: 'get',
    params: { limit }
  })
}

export const getProductCategories = () => {
  return request<{ categories: string[] }>({
    url: '/products/categories',
    method: 'get'
  })
}

export const getCategories = () => {
  return request<Category[]>({
    url: '/categories',
    method: 'get'
  })
}

export const getProductById = (id: number) => {
  return request<Product>({
    url: `/products/${id}`,
    method: 'get'
  })
}

export const createProduct = (data: CreateProductParams) => {
  return request<Product>({
    url: '/products',
    method: 'post',
    data
  })
}

export const updateProduct = (id: number, data: UpdateProductParams) => {
  return request<Product>({
    url: `/products/${id}`,
    method: 'put',
    data
  })
}

export const deleteProduct = (id: number) => {
  return request({
    url: `/products/${id}`,
    method: 'delete'
  })
}

export const toggleFeatured = (id: number) => {
  return request<{ is_featured: number; message: string }>({
    url: `/products/${id}/feature`,
    method: 'post'
  })
}

export const toggleActive = (id: number) => {
  return request<{ is_active: number; message: string }>({
    url: `/products/${id}/toggle`,
    method: 'post'
  })
}
