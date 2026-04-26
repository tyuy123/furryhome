export interface User {
  id: number
  username: string
  nickname?: string
  email?: string
  phone?: string
  avatar_url?: string
  background_url?: string
  bio?: string
  tagline?: string
  province?: string
  city?: string
  district?: string
  address?: string
  following_count?: number
  follower_count?: number
  is_admin: boolean
  is_active: boolean
  created_at?: string
  updated_at?: string
}

export interface UserUpdateParams {
  nickname?: string
  email?: string
  phone?: string
  avatar_url?: string
  background_url?: string
  bio?: string
  tagline?: string
  province?: string
  city?: string
  district?: string
  address?: string
}

export interface UserPublic {
  id: number
  username: string
  nickname?: string
  avatar_url?: string
  is_admin: boolean
}

export interface UserPublicProfile {
  id: number
  username: string
  nickname?: string
  avatar_url?: string
  background_url?: string
  bio?: string
  tagline?: string
  city?: string
  province?: string
  following_count: number
  follower_count: number
  pet_count: number
  video_count: number
  is_following: boolean
  is_self: boolean
  created_at?: string
}

export interface FollowUser {
  id: number
  username: string
  nickname?: string
  avatar_url?: string
  bio?: string
  following_count: number
  follower_count: number
  is_following?: boolean
}

export interface ActivityItem {
  id: number
  type: 'pet' | 'video' | 'pet_comment' | 'video_comment'
  title: string
  image_url?: string
  description?: string
  content?: string
  likes_count: number
  comments_count: number
  views_count?: number
  pet_id?: number
  video_id?: number
  user?: UserPublic
  created_at: string
}

export interface FollowResponse {
  success: boolean
  message: string
  following: {
    id: number
    username?: string
    nickname?: string
    avatar_url?: string
    follower_count: number
  }
}

export interface FollowStatus {
  is_following: boolean
}

export interface CaptchaResponse {
  captcha_id: string
  image_data: string
}

export interface LoginWithCaptchaParams {
  username: string
  password: string
  captcha_id: string
  captcha_code: string
}

export interface RegisterWithCaptchaParams {
  username: string
  phone: string
  verify_code: string
  password: string
  email?: string
  nickname?: string
  captcha_id: string
  captcha_code: string
}

export interface LoginParams {
  username: string
  password: string
}

export interface RegisterParams {
  username: string
  password: string
  nickname?: string
  email?: string
  phone?: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user?: User
}

export interface Product {
  id: number
  name: string
  image_url?: string
  images?: string
  description?: string
  price: number
  original_price?: number
  stock: number
  category_id?: number
  category?: string
  category_name?: string
  is_featured: number
  is_active: number
  sales_count: number
  created_at?: string
  updated_at?: string
}

export interface ProductPublic {
  id: number
  name: string
  image_url?: string
  images?: string
  description?: string
  price: number
  original_price?: number
  stock: number
  category_id?: number
  category?: string
  category_name?: string
  is_featured: number
  is_active: number
  sales_count: number
  created_at?: string
  updated_at?: string
}

export interface Pet {
  id: number
  name: string
  image_url?: string
  description?: string
  owner_id: number
  is_featured: number
  likes_count: number
  views_count: number
  comments_count: number
  heat_score: number
  is_liked?: boolean
  owner?: UserPublic
  created_at?: string
  updated_at?: string
}

export interface PetComment {
  id: number
  pet_id: number
  user_id: number
  parent_id: number | null
  reply_to_user_id: number | null
  content: string
  likes_count: number
  dislikes_count: number
  user?: UserPublic
  reply_to_user?: UserPublic
  replies?: PetComment[]
  is_liked?: boolean
  is_disliked?: boolean
  created_at?: string
}

export interface PetCommentParams {
  content: string
  parent_id?: number
  reply_to_user_id?: number
}

export interface CartItem {
  id: number
  name: string
  price: number
  image: string
  quantity: number
}

export interface Order {
  id: number
  order_no: string
  user_id: number
  total_amount: number
  status: 'pending' | 'paid' | 'shipped' | 'completed' | 'cancelled'
  items?: OrderItem[]
  created_at?: string
  updated_at?: string
}

export interface OrderItem {
  id: number
  order_id: number
  product_id: number
  product_name: string
  product_image?: string
  price: number
  quantity: number
}

export interface CreateOrderParams {
  items: {
    product_id: number
    product_name: string
    product_image?: string
    price: number
    quantity: number
  }[]
}

export interface PaginatedResponse<T> extends Array<T> {
  total?: number
  page?: number
  page_size?: number
  total_pages?: number
}

export interface ApiResponse<T> {
  success: boolean
  code: number
  message: string
  data: T
  pagination?: {
    total: number
    page: number
    page_size: number
    total_pages?: number
  }
  error_code?: string
  timestamp?: number
}

export interface Config {
  theme: 'light' | 'dark'
  language: string
  notifications: boolean
}

export interface PetParams {
  skip?: number
  limit?: number
  is_featured?: number
  sort_by?: string
  owner_id?: number
}

export interface ProductParams {
  skip?: number
  limit?: number
  is_featured?: number
  category_id?: number
  is_active?: number
}

export interface OrderParams {
  skip?: number
  limit?: number
  status?: string
  is_reviewed?: boolean
}

export interface LikeResponse {
  liked: boolean
  likes_count: number
  heat_score: number
}

export interface SearchResult {
  pets: Pet[]
  products: Product[]
  total_pets: number
  total_products: number
}

export interface Video {
  id: number
  title: string
  description?: string
  video_url: string
  thumbnail_url?: string
  user_id: number
  pet_id?: number
  status: 'pending' | 'approved' | 'rejected'
  review_comment?: string
  review_by?: number
  reviewed_at?: string
  likes_count: number
  views_count: number
  comments_count: number
  heat_score: number
  duration: number
  file_size: number
  is_liked?: boolean
  user?: UserPublic
  created_at?: string
  updated_at?: string
}

export interface VideoComment {
  id: number
  video_id: number
  user_id: number
  parent_id: number | null
  reply_to_user_id: number | null
  content: string
  likes_count: number
  dislikes_count: number
  user?: UserPublic
  reply_to_user?: UserPublic
  replies?: VideoComment[]
  is_liked?: boolean
  is_disliked?: boolean
  created_at?: string
}

export interface VideoCommentParams {
  content: string
  parent_id?: number
  reply_to_user_id?: number
}

export interface CommentLikeResponse {
  is_liked: boolean
  is_disliked: boolean
  likes_count: number
  dislikes_count: number
}

export interface VideoParams {
  skip?: number
  limit?: number
  search?: string
  status?: string
  sort_by?: string
  user_id?: number
}

export interface VideoUploadParams {
  title: string
  description?: string
  pet_id?: number
}

export interface VideoReviewParams {
  review_comment?: string
}

export interface Message {
  id: number
  conversation_id: number
  sender_id: number
  receiver_id: number
  content: string
  is_read: boolean
  created_at: string
}

export interface MessageConversation {
  id: number
  user1_id: number
  user2_id: number
  last_message_at: string
  created_at: string
  unread_count: number
  last_message: string
  other_user_id: number
  other_user_nickname: string
  other_user_avatar_url: string
}

export interface MessageConversationDetail {
  conversation: MessageConversation
  messages: Message[]
  total_messages: number
  is_new?: boolean
}

export interface SendMessageParams {
  receiver_id: number
  content: string
}

export interface MessageParams {
  skip?: number
  limit?: number
  conversation_id?: number
  user_id?: number
}

export interface CheckInStatus {
  today_checked: boolean
  current_points: number
  total_points: number
  streak_days: number
  last_check_in: string | null
}

export interface CheckInRecord {
  id: number
  user_id: number
  check_in_date: string
  points_earned: number
  streak_days: number
  created_at: string
}

export interface PointsRecord {
  id: number
  user_id: number
  points: number
  balance_before: number
  balance_after: number
  type: string
  description: string | null
  created_at: string
}

export interface PointsProduct {
  id: number
  name: string
  image_url: string
  description: string | null
  points_price: number
  stock: number
  sales_count: number
  category: string
  is_active: boolean
  is_featured: boolean
  sort_order: number
  created_at: string
  updated_at: string | null
}

export interface PointsOrder {
  id: number
  order_no: string
  user_id: number
  product_id: number
  product_name: string | null
  product_image: string | null
  points_spent: number
  quantity: number
  status: string
  contact_name: string | null
  contact_phone: string | null
  address: string | null
  remark: string | null
  created_at: string
  updated_at: string | null
}

export interface ExchangeParams {
  product_id: number
  quantity: number
  contact_name?: string
  contact_phone?: string
  address?: string
  remark?: string
}

export interface ProductReview {
  id: number
  order_id: number
  product_id: number
  user_id: number
  rating: number
  content: string | null
  images: string[] | string | null
  is_anonymous: boolean
  like_count: number
  reply_count: number
  is_visible: boolean
  created_at: string
  updated_at: string | null
  user_nickname: string | null
  user_avatar: string | null
  product_name: string | null
  product_image: string | null
  follow_content: string | null
  follow_images: string[] | string | null
  follow_created_at: string | null
  has_follow: boolean
}

export interface ReviewCreateParams {
  order_id: number
  rating: number
  content?: string
  images?: string
  is_anonymous?: boolean
}

export interface FollowReviewCreateParams {
  review_id: number
  content?: string
  images?: string
}

export interface ProductRatingStats {
  average_rating: number
  total_count: number
  rating_distribution: {
    '1': number
    '2': number
    '3': number
    '4': number
    '5': number
  }
}

export type SessionStatus = 'pending' | 'active' | 'closed'
export type SenderType = 'user' | 'admin'

export interface SupportMessage {
  id: number
  session_id: number
  sender_type: SenderType
  sender_id: number
  content: string
  is_read: boolean
  created_at: string
}

export interface SupportSession {
  id: number
  user_id: number
  admin_id: number | null
  status: SessionStatus
  subject: string | null
  last_message_at: string
  created_at: string
  updated_at: string
  user_nickname?: string
  user_avatar_url?: string
  admin_nickname?: string
  admin_avatar_url?: string
  unread_count: number
  last_message?: string
}

export interface SupportSessionDetail {
  session: SupportSession
  messages: SupportMessage[]
  total_messages: number
}

export interface WebSocketMessage {
  type: 'message' | 'session_update' | 'typing' | 'read_receipt' | 'error' | 'connected'
  session_id?: number
  content?: string
  sender_type?: SenderType
  sender_id?: number
  timestamp?: string
  data?: Record<string, any>
  id?: number
  is_read?: boolean
}
