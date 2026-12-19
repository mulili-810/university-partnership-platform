import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../store/user'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue'), meta: { title: '登录' } },
  { path: '/register', component: () => import('../views/Register.vue'), meta: { title: '注册' } },
  { path: '/audit-status', component: () => import('../views/AuditStatus.vue'), meta: { title: '审核状态' } },
  {
    path: '/',
    component: () => import('../layout/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/Dashboard.vue'), meta: { title: '首页' } },
      { path: 'organizations', component: () => import('../views/OrganizationList.vue'), meta: { title: '合作单位' } },
      { path: 'organizations/:id', component: () => import('../views/OrganizationDetail.vue'), meta: { title: '单位详情' } },
      { path: 'resources', component: () => import('../views/ResourceList.vue'), meta: { title: '合作资源' } },
      { path: 'resources/new', component: () => import('../views/ResourceEdit.vue'), meta: { title: '发布资源', roles: ['LIAISON'] } },
      { path: 'resources/:id/edit', component: () => import('../views/ResourceEdit.vue'), meta: { title: '编辑资源', roles: ['LIAISON', 'ADMIN'] } },
      { path: 'resources/:id', component: () => import('../views/ResourceDetail.vue'), meta: { title: '资源详情' } },
      { path: 'achievements', component: () => import('../views/AchievementList.vue'), meta: { title: '科研成果' } },
      { path: 'achievements/new', component: () => import('../views/AchievementEdit.vue'), meta: { title: '发布成果', roles: ['TEACHER', 'STUDENT'] } },
      { path: 'achievements/:id/edit', component: () => import('../views/AchievementEdit.vue'), meta: { title: '编辑成果', roles: ['TEACHER', 'STUDENT', 'ADMIN'] } },
      { path: 'achievements/:id', component: () => import('../views/AchievementDetail.vue'), meta: { title: '成果详情' } },
      { path: 'applications', component: () => import('../views/ApplicationList.vue'), meta: { title: '合作申请' } },
      { path: 'applications/new', component: () => import('../views/ApplicationCreate.vue'), meta: { title: '发起申请', roles: ['LIAISON', 'TEACHER', 'STUDENT'] } },
      { path: 'applications/:id', component: () => import('../views/ApplicationDetail.vue'), meta: { title: '申请详情' } },
      { path: 'profile', component: () => import('../views/Profile.vue'), meta: { title: '个人信息' } },
      { path: 'admin/notifications', component: () => import('../views/admin/Notifications.vue'), meta: { title: '审核提醒', roles: ['ADMIN'] } },
      { path: 'admin/users', component: () => import('../views/admin/UserAudit.vue'), meta: { title: '用户审核', roles: ['ADMIN'] } },
      { path: 'admin/dashboard', component: () => import('../views/admin/Dashboard.vue'), meta: { title: '数据统计', roles: ['ADMIN'] } },
      { path: 'admin/data', component: () => import('../views/admin/DataManage.vue'), meta: { title: '数据管理', roles: ['ADMIN'] } },
      { path: 'admin/logs', component: () => import('../views/admin/LogList.vue'), meta: { title: '操作日志', roles: ['ADMIN'] } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to) => {
  const store = useUserStore()
  const publicPages = ['/login', '/register']

  if (!store.token) {
    if (publicPages.includes(to.path)) return true
    return '/login'
  }

  if (!store.user) {
    try {
      await store.fetchMe()
    } catch (e) {
      store.logout()
      return '/login'
    }
  }

  if (store.user?.must_change_password && to.path !== '/profile') return '/profile'

  if (store.auditStatus !== 'APPROVED') {
    if (['/audit-status', '/profile'].includes(to.path)) return true
    return '/audit-status'
  }

  if (publicPages.includes(to.path) || to.path === '/audit-status') {
    return '/dashboard'
  }

  if (to.meta.roles && !to.meta.roles.includes(store.role)) {
    return '/dashboard'
  }

  return true
})

export default router
