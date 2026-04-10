import { createRouter, createWebHistory } from 'vue-router'
import HomeView from './views/HomeView.vue'
import LoginView from './views/LoginView.vue'
import RegisterStudentView from './views/RegisterStudentView.vue'
import RegisterCompanyView from './views/RegisterCompanyView.vue'
import AdminDashboardView from './views/AdminDashboardView.vue'
import CompanyDashboardView from './views/CompanyDashboardView.vue'
import StudentDashboardView from './views/StudentDashboardView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/login', name: 'login', component: LoginView },
  { path: '/register-student', name: 'register-student', component: RegisterStudentView },
  { path: '/register-company', name: 'register-company', component: RegisterCompanyView },

  {
    path: '/admin',
    name: 'admin',
    component: AdminDashboardView,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/company',
    name: 'company',
    component: CompanyDashboardView,
    meta: { requiresAuth: true, role: 'company' }
  },
  {
    path: '/student',
    name: 'student',
    component: StudentDashboardView,
    meta: { requiresAuth: true, role: 'student' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const user = JSON.parse(localStorage.getItem('user') || 'null')

  if (to.meta.requiresAuth && !token) {
    return next('/login')
  }

  if (to.meta.role && user?.role !== to.meta.role) {
    return next('/login')
  }

  next()
})

export default router
