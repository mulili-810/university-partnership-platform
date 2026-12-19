<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">
        <el-icon class="logo-icon"><School /></el-icon>
        <span>商学院合作平台</span>
      </div>
      <el-menu :default-active="activeMenu" router class="menu">
        <el-menu-item-group title="业务中心">
          <el-menu-item index="/dashboard">
            <el-icon><HomeFilled /></el-icon><span>首页</span>
          </el-menu-item>
          <el-menu-item index="/organizations">
            <el-icon><OfficeBuilding /></el-icon><span>合作单位</span>
          </el-menu-item>
          <el-menu-item index="/resources">
            <el-icon><Files /></el-icon><span>合作资源</span>
          </el-menu-item>
          <el-menu-item index="/achievements">
            <el-icon><Collection /></el-icon><span>科研成果</span>
          </el-menu-item>
          <el-menu-item index="/applications">
            <el-icon><ChatLineSquare /></el-icon><span>合作申请</span>
          </el-menu-item>
        </el-menu-item-group>
        <el-menu-item-group title="个人中心">
          <el-menu-item index="/profile">
            <el-icon><User /></el-icon><span>个人信息</span>
          </el-menu-item>
        </el-menu-item-group>
        <el-menu-item-group v-if="role === 'ADMIN'" title="系统管理">
          <el-menu-item index="/admin/dashboard">
            <el-icon><DataAnalysis /></el-icon><span>数据统计</span>
          </el-menu-item>
          <el-menu-item index="/admin/notifications"><span>审核提醒 ({{ unread }})</span></el-menu-item>
          <el-menu-item index="/admin/users">
            <el-icon><Checked /></el-icon><span>用户审核</span>
          </el-menu-item>
          <el-menu-item index="/admin/data">
            <el-icon><Setting /></el-icon><span>数据管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/logs">
            <el-icon><Document /></el-icon><span>操作日志</span>
          </el-menu-item>
        </el-menu-item-group>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-breadcrumb separator="/" class="breadcrumb">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentTitle && currentTitle !== '首页'">{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <div class="search-box">
            <el-input
              v-model="keyword"
              placeholder="搜索单位 / 资源 / 成果"
              clearable
              @input="onSearchInput"
              @focus="onSearchFocus"
              @blur="onSearchBlur"
            >
              <template #prefix><el-icon><Search /></el-icon></template>
            </el-input>
            <div v-if="showDropdown" class="search-dropdown">
              <div v-if="!hasResults" class="search-empty">未找到相关内容</div>
              <template v-else>
                <div v-if="results.organizations.length" class="search-group">
                  <div class="group-title">合作单位</div>
                  <div v-for="o in results.organizations" :key="'o' + o.id" class="search-item" @mousedown.prevent="goOrg(o.id)">
                    <el-icon><OfficeBuilding /></el-icon><span>{{ o.name }}</span>
                  </div>
                </div>
                <div v-if="results.resources.length" class="search-group">
                  <div class="group-title">合作资源</div>
                  <div v-for="r in results.resources" :key="'r' + r.id" class="search-item" @mousedown.prevent="goResource(r.id)">
                    <el-icon><Files /></el-icon><span>{{ r.title }}</span>
                  </div>
                </div>
                <div v-if="results.achievements.length" class="search-group">
                  <div class="group-title">科研成果</div>
                  <div v-for="a in results.achievements" :key="'a' + a.id" class="search-item" @mousedown.prevent="goAchievement(a.id)">
                    <el-icon><Collection /></el-icon><span>{{ a.title }}</span>
                  </div>
                </div>
              </template>
            </div>
          </div>
          <el-dropdown @command="onCommand">
            <span class="user-chip">
              <el-avatar :size="28" class="avatar">{{ (realName || '?').slice(0, 1) }}</el-avatar>
              <span class="user-name">{{ realName }}</span>
              <el-tag size="small" class="role-tag">{{ roleLabel }}</el-tag>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '../api/request'
import { globalSearch } from '../api/search'
import { useUserStore } from '../store/user'

const unread=ref(0)
let notificationTimer
const refreshUnread=async()=>{if(store.role==='ADMIN'){try{unread.value=(await request.get('/admin/notifications',{params:{size:1}})).data.unread}catch(e){/* notification page exposes delivery errors */}}}
onMounted(()=>{refreshUnread();notificationTimer=setInterval(refreshUnread,30000)})
onUnmounted(()=>{clearInterval(notificationTimer);clearTimeout(timer)})
const router = useRouter()
const route = useRoute()
const store = useUserStore()

const ROLE_LABELS = {
  ADMIN: '系统管理员',
  LIAISON: '合作单位联络员',
  TEACHER: '教师',
  STUDENT: '学生'
}

const role = computed(() => store.role)
const realName = computed(() => store.realName)
const roleLabel = computed(() => ROLE_LABELS[store.role] || store.role)
const currentTitle = computed(() => route.meta.title || '')

const activeMenu = computed(() => {
  const p = route.path
  if (p.startsWith('/admin')) return p
  if (p.startsWith('/organizations')) return '/organizations'
  if (p.startsWith('/resources')) return '/resources'
  if (p.startsWith('/achievements')) return '/achievements'
  if (p.startsWith('/applications')) return '/applications'
  return p
})

// 全局检索
const keyword = ref('')
const results = ref({ organizations: [], resources: [], achievements: [] })
const showDropdown = ref(false)
let timer = null

const hasResults = computed(
  () => results.value.organizations.length || results.value.resources.length || results.value.achievements.length
)

const closeSearch = () => {
  showDropdown.value = false
  keyword.value = ''
  results.value = { organizations: [], resources: [], achievements: [] }
}

const onSearchInput = () => {
  clearTimeout(timer)
  const kw = keyword.value.trim()
  if (!kw) {
    results.value = { organizations: [], resources: [], achievements: [] }
    showDropdown.value = false
    return
  }
  timer = setTimeout(async () => {
    try {
      const res = await globalSearch(kw)
      results.value = res.data
      showDropdown.value = true
    } catch (e) {
      results.value = { organizations: [], resources: [], achievements: [] }
    }
  }, 300)
}

const onSearchFocus = () => {
  if (keyword.value.trim()) showDropdown.value = true
}
const onSearchBlur = () => {
  setTimeout(() => {
    showDropdown.value = false
  }, 150)
}

const goOrg = (id) => { closeSearch(); router.push('/organizations/' + id) }
const goResource = (id) => { closeSearch(); router.push('/resources/' + id) }
const goAchievement = (id) => { closeSearch(); router.push('/achievements/' + id) }

const onCommand = (cmd) => {
  if (cmd === 'logout') {
    store.logout()
    router.push('/login')
  } else if (cmd === 'profile') {
    router.push('/profile')
  }
}
</script>

<style scoped>
.layout {
  min-height: 100vh;
}
.aside {
  background: #001529;
}
.logo {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #fff;
  font-size: 16px;
  font-weight: 600;
}
.logo-icon {
  font-size: 22px;
  color: #1890ff;
}
.menu {
  border-right: none;
  background: #001529;
}
.menu :deep(.el-menu-item) {
  color: #c8c9cc;
  height: 46px;
}
.menu :deep(.el-menu-item:hover) {
  color: #fff;
}
.menu :deep(.el-menu-item.is-active) {
  background: #1890ff;
  color: #fff;
}
.menu :deep(.el-menu-item-group__title) {
  padding: 10px 0 4px 16px;
  color: #6b7280;
  font-size: 12px;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #eee;
  background: #fff;
  padding: 0 20px;
}
.header-left {
  display: flex;
  align-items: center;
}
.breadcrumb {
  font-size: 14px;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}
.search-box {
  position: relative;
  width: 280px;
}
.search-dropdown {
  position: absolute;
  top: 38px;
  left: 0;
  right: 0;
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
  max-height: 360px;
  overflow-y: auto;
  z-index: 2000;
}
.search-empty {
  padding: 16px;
  text-align: center;
  color: #909399;
  font-size: 13px;
}
.search-group {
  padding: 6px 0;
}
.group-title {
  padding: 6px 14px;
  font-size: 12px;
  color: #909399;
}
.search-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  font-size: 14px;
  color: #303133;
  cursor: pointer;
}
.search-item:hover {
  background: #f5f7fa;
}
.search-item .el-icon {
  color: #1890ff;
}
.user-chip {
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: #303133;
}
.avatar {
  background: #1890ff;
  color: #fff;
}
.user-name {
  font-size: 14px;
}
.role-tag {
  border: none;
  background: #f0f2f5;
}
.main {
  background: #f0f2f5;
  padding: 16px;
}
</style>
