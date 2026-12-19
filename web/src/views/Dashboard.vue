<template>
  <div class="dashboard">
    <div class="banner">
      <div class="banner-text">
        <div class="greeting">{{ greeting }}，{{ realName }}！</div>
        <div class="sub">欢迎使用商学院合作单位交流与合作管理平台</div>
        <div class="role-line">当前身份：{{ roleLabel }}</div>
      </div>
      <el-icon class="banner-icon"><School /></el-icon>
    </div>

    <div class="section-title">功能导航</div>
    <div class="module-grid">
      <el-card
        v-for="m in visibleModules"
        :key="m.path"
        class="module-card"
        shadow="hover"
        @click="$router.push(m.path)"
      >
        <div class="module-icon" :style="{ background: m.color }">
          <el-icon :size="26"><component :is="m.icon" /></el-icon>
        </div>
        <div class="module-body">
          <div class="module-title">{{ m.title }}</div>
          <div class="module-desc">{{ m.desc }}</div>
        </div>
        <el-icon class="module-arrow"><ArrowRight /></el-icon>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useUserStore } from '../store/user'

const store = useUserStore()
const ROLE_LABELS = {
  ADMIN: '系统管理员',
  LIAISON: '合作单位联络员',
  TEACHER: '教师',
  STUDENT: '学生'
}

const realName = computed(() => store.realName)
const role = computed(() => store.role)
const roleLabel = computed(() => ROLE_LABELS[store.role] || store.role)

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 12) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const ALL_MODULES = [
  { icon: 'OfficeBuilding', title: '合作单位', desc: '浏览合作单位信息与联系方式', path: '/organizations', color: '#1890ff', roles: ['ADMIN', 'LIAISON', 'TEACHER', 'STUDENT'] },
  { icon: 'Files', title: '合作资源', desc: '合作项目、实习岗位、招聘信息', path: '/resources', color: '#52c41a', roles: ['ADMIN', 'LIAISON', 'TEACHER', 'STUDENT'] },
  { icon: 'Collection', title: '科研成果', desc: '论文、专利、科研项目等成果', path: '/achievements', color: '#722ed1', roles: ['ADMIN', 'LIAISON', 'TEACHER', 'STUDENT'] },
  { icon: 'ChatLineSquare', title: '合作申请', desc: '发起申请、处理申请、站内消息', path: '/applications', color: '#fa8c16', roles: ['ADMIN', 'LIAISON', 'TEACHER', 'STUDENT'] },
  { icon: 'CirclePlus', title: '发布资源', desc: '联络员发布本单位合作资源', path: '/resources/new', color: '#13c2c2', roles: ['LIAISON'] },
  { icon: 'EditPen', title: '发布成果', desc: '教师 / 学生发布科研成果', path: '/achievements/new', color: '#eb2f96', roles: ['TEACHER', 'STUDENT'] },
  { icon: 'DataAnalysis', title: '数据统计', desc: '平台数据概览与统计', path: '/admin/dashboard', color: '#fa541c', roles: ['ADMIN'] },
  { icon: 'Checked', title: '用户审核', desc: '审核新注册用户', path: '/admin/users', color: '#2f54eb', roles: ['ADMIN'] },
  { icon: 'Setting', title: '数据管理', desc: '全量数据维护', path: '/admin/data', color: '#a0d911', roles: ['ADMIN'] },
  { icon: 'Document', title: '操作日志', desc: '查看操作记录', path: '/admin/logs', color: '#08979c', roles: ['ADMIN'] },
  { icon: 'User', title: '个人信息', desc: '维护本人资料', path: '/profile', color: '#8c8c8c', roles: ['ADMIN', 'LIAISON', 'TEACHER', 'STUDENT'] }
]

const visibleModules = computed(() => ALL_MODULES.filter((m) => m.roles.includes(role.value)))
</script>

<style scoped>
.dashboard {
  min-height: 100%;
}
.banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 32px 36px;
  border-radius: 10px;
  background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
  color: #fff;
  margin-bottom: 20px;
}
.banner-text .greeting {
  font-size: 24px;
  font-weight: 600;
}
.banner-text .sub {
  margin-top: 8px;
  font-size: 14px;
  opacity: 0.92;
}
.banner-text .role-line {
  margin-top: 8px;
  font-size: 13px;
  opacity: 0.85;
}
.banner-icon {
  font-size: 72px;
  opacity: 0.3;
}
.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}
.module-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 16px;
}
.module-card {
  cursor: pointer;
}
.module-card :deep(.el-card__body) {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px;
}
.module-icon {
  width: 52px;
  height: 52px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}
.module-body {
  flex: 1;
  min-width: 0;
}
.module-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}
.module-desc {
  margin-top: 4px;
  font-size: 12px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.module-arrow {
  color: #c0c4cc;
}
</style>
