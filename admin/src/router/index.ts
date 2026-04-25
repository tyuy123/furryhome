import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/stores'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '数据概览' }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/Users.vue'),
        meta: { title: '用户管理' }
      },
      {
        path: 'pets',
        name: 'Pets',
        component: () => import('@/views/Pets.vue'),
        meta: { title: '宠物管理' }
      },
      {
        path: 'products',
        name: 'Products',
        component: () => import('@/views/Products.vue'),
        meta: { title: '商品管理' }
      },
      {
        path: 'orders',
        name: 'Orders',
        component: () => import('@/views/Orders.vue'),
        meta: { title: '订单管理' }
      },
      {
        path: 'videos',
        name: 'Videos',
        component: () => import('@/views/Videos.vue'),
        meta: { title: '视频审核' }
      },
      {
        path: 'pet-comments',
        name: 'PetComments',
        component: () => import('@/views/PetComments.vue'),
        meta: { title: '宠物评论管理' }
      },
      {
        path: 'product-reviews',
        name: 'ProductReviews',
        component: () => import('@/views/Reviews.vue'),
        meta: { title: '商品评价管理' }
      },
      {
        path: 'video-comments',
        name: 'VideoComments',
        component: () => import('@/views/VideoComments.vue'),
        meta: { title: '视频评论管理' }
      },
      {
        path: 'messages',
        name: 'Messages',
        component: () => import('@/views/Messages.vue'),
        meta: { title: '私信管理' }
      },
      {
        path: 'support',
        name: 'Support',
        component: () => import('@/views/Support.vue'),
        meta: { title: '客服管理' }
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/Settings.vue'),
        meta: { title: '系统设置' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, _from, next) => {
  const userStore = useUserStore()
  
  document.title = `${to.meta.title || '后台管理'} - FurryHome`
  
  if (to.meta.requiresAuth !== false) {
    if (!userStore.isLoggedIn) {
      next({
        path: '/login',
        query: { redirect: to.fullPath }
      })
      return
    }
    
    if (!userStore.userInfo) {
      try {
        await userStore.fetchUserInfo()
      } catch {
        next({
          path: '/login',
          query: { redirect: to.fullPath }
        })
        return
      }
    }
  }
  
  if (to.path === '/login' && userStore.isLoggedIn) {
    next({ path: '/dashboard' })
    return
  }
  
  next()
})

export default router
