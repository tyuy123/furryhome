import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw, RouteLocationNormalized } from 'vue-router'
import { useUserStore } from '@/stores'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { title: '首页', requiresAuth: false }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册', requiresAuth: false }
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('@/views/ForgotPassword.vue'),
    meta: { title: '忘记密码', requiresAuth: false }
  },
  {
    path: '/pets',
    name: 'Pets',
    component: () => import('@/views/Pets.vue'),
    meta: { title: '宠物瞬间', requiresAuth: false }
  },
  {
    path: '/pets/:id',
    name: 'PetDetail',
    component: () => import('@/views/PetDetail.vue'),
    meta: { title: '宠物详情', requiresAuth: false }
  },
  {
    path: '/products',
    name: 'Products',
    component: () => import('@/views/Products.vue'),
    meta: { title: '商品列表', requiresAuth: false }
  },
  {
    path: '/products/:id',
    name: 'ProductDetail',
    component: () => import('@/views/ProductDetail.vue'),
    meta: { title: '商品详情', requiresAuth: false }
  },
  {
    path: '/cart',
    name: 'Cart',
    component: () => import('@/views/Cart.vue'),
    meta: { title: '购物车', requiresAuth: false }
  },
  {
    path: '/order-confirm',
    name: 'OrderConfirm',
    component: () => import('@/views/OrderConfirm.vue'),
    meta: { title: '确认订单', requiresAuth: true }
  },
  {
    path: '/orders',
    name: 'Orders',
    component: () => import('@/views/Orders.vue'),
    meta: { title: '我的订单', requiresAuth: true }
  },
  {
    path: '/videos',
    name: 'Videos',
    component: () => import('@/views/Videos.vue'),
    meta: { title: '宠物视频', requiresAuth: false }
  },
  {
    path: '/videos/:id',
    name: 'VideoDetail',
    component: () => import('@/views/VideoDetail.vue'),
    meta: { title: '视频详情', requiresAuth: false }
  },
  {
    path: '/videos/my',
    name: 'MyVideos',
    component: () => import('@/views/MyVideos.vue'),
    meta: { title: '我的视频', requiresAuth: true }
  },
  {
    path: '/video-upload',
    name: 'VideoUpload',
    component: () => import('@/views/VideoUpload.vue'),
    meta: { title: '上传视频', requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  {
    path: '/virtual-pet',
    name: 'VirtualPet',
    component: () => import('@/views/VirtualPet.vue'),
    meta: { title: '我的虚拟宠物', requiresAuth: true }
  },
  {
    path: '/users/:id',
    name: 'UserProfile',
    component: () => import('@/views/UserProfile.vue'),
    meta: { title: '用户主页', requiresAuth: false }
  },
  {
    path: '/social/me/following',
    name: 'MyFollowing',
    component: () => import('@/views/FollowList.vue'),
    meta: { title: '我的关注', requiresAuth: true }
  },
  {
    path: '/social/me/followers',
    name: 'MyFollowers',
    component: () => import('@/views/FollowList.vue'),
    meta: { title: '我的粉丝', requiresAuth: true }
  },
  {
    path: '/social/users/:id/following',
    name: 'UserFollowing',
    component: () => import('@/views/FollowList.vue'),
    meta: { title: 'TA的关注', requiresAuth: false }
  },
  {
    path: '/social/users/:id/followers',
    name: 'UserFollowers',
    component: () => import('@/views/FollowList.vue'),
    meta: { title: 'TA的粉丝', requiresAuth: false }
  },
  {
    path: '/messages',
    name: 'Messages',
    component: () => import('@/views/Messages.vue'),
    meta: { title: '私信', requiresAuth: true }
  },
  {
    path: '/support',
    name: 'Support',
    component: () => import('@/views/SupportChat.vue'),
    meta: { title: '在线客服', requiresAuth: true }
  },
  {
    path: '/points-mall',
    name: 'PointsMall',
    component: () => import('@/views/PointsMall.vue'),
    meta: { title: '积分商城', requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to: RouteLocationNormalized, _from: RouteLocationNormalized) => {
  const userStore = useUserStore()
  
  document.title = `${(to.meta.title as string) || '首页'} - FurryHome`
  
  if (to.meta.requiresAuth) {
    if (!userStore.isLoggedIn) {
      return {
        path: '/login',
        query: { redirect: to.fullPath }
      }
    }
    
    if (!userStore.userInfo) {
      try {
        await userStore.fetchUserInfo()
      } catch {
        return {
          path: '/login',
          query: { redirect: to.fullPath }
        }
      }
    }
  }
  
  if ((to.path === '/login' || to.path === '/register') && userStore.isLoggedIn) {
    return { path: '/' }
  }
})

export default router
