import { createRouter, createWebHistory } from 'vue-router'
import store from '../store'

// Import components
import Login from '../components/Login.vue'
import Register from '../components/Register.vue'
import AdminDashboard from '../components/AdminDashboard.vue'
import UserDashboard from '../components/UserDashboard.vue'
import LotManager from '../components/LotManager.vue'
import Booking from '../components/Booking.vue'
import UserReservations from '../components/UserReservations.vue'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { guest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { guest: true }
  },
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: AdminDashboard,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/lots',
    name: 'LotManager',
    component: LotManager,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/dashboard',
    name: 'UserDashboard',
    component: UserDashboard,
    meta: { requiresAuth: true, requiresUser: true }
  },
  {
    path: '/booking',
    name: 'Booking',
    component: Booking,
    meta: { requiresAuth: true, requiresUser: true }
  },
  {
    path: '/booking/:lotId',
    name: 'BookingDetails',
    component: Booking,
    meta: { requiresAuth: true, requiresUser: true },
    props: true
  },
  {
    path: '/user/reservations',
    name: 'UserReservations',
    component: UserReservations,
    meta: { requiresAuth: true, requiresUser: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guards
router.beforeEach((to, from, next) => {
  const isAuthenticated = store.getters['auth/isAuthenticated']
  const user = store.getters['auth/user']
  
  // Check if route requires authentication
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!isAuthenticated) {
      next('/login')
      return
    }
    
    // Check admin access
    if (to.matched.some(record => record.meta.requiresAdmin)) {
      if (!user || user.role !== 'admin') {
        next('/dashboard')
        return
      }
    }
    
    // Check user access
    if (to.matched.some(record => record.meta.requiresUser)) {
      if (!user || user.role !== 'user') {
        next('/admin')
        return
      }
    }
  }
  
  // Redirect authenticated users away from guest pages
  if (to.matched.some(record => record.meta.guest)) {
    if (isAuthenticated) {
      if (user && user.role === 'admin') {
        next('/admin')
        return
      } else {
        next('/dashboard')
        return
      }
    }
  }
  
  next()
})

export default router
