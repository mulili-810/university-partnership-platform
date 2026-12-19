<template>
  <div v-loading="loading">
    <el-row :gutter="16">
      <el-col :span="6" v-for="c in topCards" :key="c.label">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-value" :style="{ color: c.color }">{{ c.value }}</div>
          <div class="stat-label">{{ c.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="12">
        <el-card header="用户分布">
          <div v-for="(v, k) in ROLE_LABELS" :key="k" class="bar-row">
            <span class="bar-label">{{ v }}</span>
            <el-progress :percentage="percent(stats.users.by_role[k], stats.users.total)" :color="'#1890ff'" />
            <span class="bar-num">{{ stats.users.by_role[k] || 0 }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="申请状态分布">
          <div v-for="(v, k) in APP_STATUS_LABELS" :key="k" class="bar-row">
            <span class="bar-label">{{ v }}</span>
            <el-progress :percentage="percent(stats.applications.by_status[k], stats.applications.total)" :color="'#52c41a'" />
            <span class="bar-num">{{ stats.applications.by_status[k] || 0 }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="12">
        <el-card header="资源类型分布">
          <div v-for="(v, k) in RESOURCE_TYPE_LABELS" :key="k" class="bar-row">
            <span class="bar-label">{{ v }}</span>
            <el-progress :percentage="percent(stats.resources.by_type[k], stats.resources.total)" :color="'#fa8c16'" />
            <span class="bar-num">{{ stats.resources.by_type[k] || 0 }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="成果类型分布">
          <div v-for="(v, k) in ACH_TYPE_LABELS" :key="k" class="bar-row">
            <span class="bar-label">{{ v }}</span>
            <el-progress :percentage="percent(stats.achievements.by_type[k], stats.achievements.total)" :color="'#722ed1'" />
            <span class="bar-num">{{ stats.achievements.by_type[k] || 0 }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { getStats } from '../../api/admin'
import { ROLE_LABELS, APP_STATUS_LABELS, RESOURCE_TYPE_LABELS, ACH_TYPE_LABELS } from '../../utils/dict'

const loading = ref(false)
const stats = ref({
  users: { total: 0, pending: 0, by_role: {} },
  organizations: { total: 0, normal: 0, by_type: {} },
  resources: { total: 0, by_type: {}, by_status: {} },
  achievements: { total: 0, by_type: {} },
  applications: { total: 0, pending: 0, by_status: {} }
})

const topCards = computed(() => [
  { label: '注册用户', value: stats.value.users.total, color: '#1890ff' },
  { label: '待审核用户', value: stats.value.users.pending, color: '#fa8c16' },
  { label: '合作单位', value: stats.value.organizations.total, color: '#52c41a' },
  { label: '合作资源', value: stats.value.resources.total, color: '#722ed1' },
  { label: '科研成果', value: stats.value.achievements.total, color: '#eb2f96' },
  { label: '合作申请', value: stats.value.applications.total, color: '#13c2c2' },
  { label: '待处理申请', value: stats.value.applications.pending, color: '#fa541c' }
])

const percent = (v, total) => (total ? Math.round((v / total) * 100) : 0)

const load = async () => {
  loading.value = true
  try {
    const res = await getStats()
    stats.value = res.data
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.stat-card {
  text-align: center;
}
.stat-value {
  font-size: 28px;
  font-weight: 600;
}
.stat-label {
  color: #909399;
  margin-top: 8px;
}
.bar-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}
.bar-label {
  width: 90px;
  flex-shrink: 0;
  color: #606266;
}
.bar-num {
  width: 40px;
  text-align: right;
  flex-shrink: 0;
  color: #303133;
}
</style>
