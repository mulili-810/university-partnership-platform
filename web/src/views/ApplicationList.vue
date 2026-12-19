<template>
  <div>
    <el-card>
      <div class="toolbar">
        <el-radio-group v-model="scope" @change="onScopeChange">
          <el-radio-button value="ALL">全部</el-radio-button>
          <el-radio-button value="MY">我申请的</el-radio-button>
          <el-radio-button value="RECEIVED">待我处理</el-radio-button>
        </el-radio-group>
        <el-select v-model="status" placeholder="状态" clearable style="width: 140px" @change="onSearch">
          <el-option v-for="(v, k) in APP_STATUS_LABELS" :key="k" :label="v" :value="k" />
        </el-select>
        <div class="spacer" />
        <el-button type="primary" @click="$router.push('/applications/new')">
          <el-icon><Plus /></el-icon>发起申请
        </el-button>
      </div>

      <el-table :data="items" v-loading="loading">
        <el-table-column label="申请对象" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <el-link type="primary" @click="$router.push(`/applications/${row.id}`)">{{ row.target_title || '—' }}</el-link>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="110">
          <template #default="{ row }">{{ TARGET_TYPE_LABELS[row.target_type] || row.target_type || '—' }}</template>
        </el-table-column>
        <el-table-column prop="applicant_name" label="申请人" width="110" />
        <el-table-column prop="processor_name" label="处理方" width="110" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTag(row.status)">{{ APP_STATUS_LABELS[row.status] || row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="提交时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="90" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="$router.push(`/applications/${row.id}`)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        class="pager"
        layout="total, prev, pager, next"
        :total="total"
        :page-size="size"
        :current-page="page"
        @current-change="onPageChange"
      />
    </el-card>
  </div>
</template>

<script setup>
import { formatTime } from '../utils/time'
import { onMounted, ref } from 'vue'
import { listApplications } from '../api/application'
import { APP_STATUS_LABELS, TARGET_TYPE_LABELS } from '../utils/dict'

const loading = ref(false)
const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const scope = ref('ALL')
const status = ref('')

const statusTag = (s) => ({ PENDING: 'warning', ACCEPTED: 'success', REJECTED: 'danger' }[s] || 'info')

const load = async () => {
  loading.value = true
  try {
    const params = { scope: scope.value, page: page.value, size: size.value }
    if (status.value) params.status = status.value
    const res = await listApplications(params)
    items.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

const onScopeChange = () => {
  page.value = 1
  load()
}
const onSearch = () => {
  page.value = 1
  load()
}
const onPageChange = (p) => {
  page.value = p
  load()
}

onMounted(load)
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  align-items: center;
}
.spacer {
  flex: 1;
}
.pager {
  margin-top: 16px;
  justify-content: flex-end;
}
</style>
