import request from '@/utils/request'

export interface VirtualPet {
  id: number
  user_id: number
  name: string
  hunger: number
  hunger_status: 'dead' | 'full' | 'normal' | 'hungry'
  is_dead: boolean
  pet_type: string
  created_at: string
  last_feed_time: string | null
}

export interface VirtualPetDetail extends VirtualPet {
  minutes_to_starve: number | null
  can_feed: boolean
}

export interface AdoptResult {
  success: boolean
  pet: VirtualPet | null
  message: string
}

export interface FeedResult {
  success: boolean
  hunger_before: number
  hunger_after: number
  hunger_status: string
  message: string
}

export const getMyPet = (): Promise<VirtualPetDetail | null> => {
  return request({
    url: '/virtual-pet/me',
    method: 'get'
  }).then((res: any) => res.data || null)
}

export const adoptPet = (name?: string): Promise<AdoptResult> => {
  return request({
    url: '/virtual-pet/adopt',
    method: 'post',
    data: { name }
  }).then((res: any) => res.data)
}

export const feedPet = (foodAmount: number = 1): Promise<FeedResult> => {
  return request({
    url: '/virtual-pet/feed',
    method: 'post',
    data: { food_amount: foodAmount }
  }).then((res: any) => res.data)
}

export const renamePet = (name: string): Promise<{ message: string }> => {
  return request({
    url: '/virtual-pet/rename',
    method: 'post',
    data: { name }
  })
}

export const revivePet = (): Promise<{ message: string }> => {
  return request({
    url: '/virtual-pet/revive',
    method: 'post'
  })
}
