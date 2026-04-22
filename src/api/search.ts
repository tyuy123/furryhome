import request from '@/utils/request'
import type { SearchResult } from '@/types'

export const search = (query: string, limit: number = 10): Promise<SearchResult> => {
  return request({
    url: '/search',
    method: 'get',
    params: {
      q: query,
      limit
    }
  })
}

export const searchPets = (query: string, limit: number = 20): Promise<{ data: any[], total: number }> => {
  return request({
    url: '/pets',
    method: 'get',
    params: {
      search: query,
      limit
    }
  })
}

export const searchProducts = (query: string, limit: number = 20): Promise<{ data: any[], total: number }> => {
  return request({
    url: '/products',
    method: 'get',
    params: {
      search: query,
      limit
    }
  })
}
