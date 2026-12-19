<template>
  <div>
    <el-card>
      <div class="toolbar">
        <el-input v-model="keyword" placeholder="搜索操作内容/类型" clearable style="width: 260px" @keyup.enter="onSearch" />
        <el-button type="primary" @click="onSearch">查询</el-button>
      </div>

      <el-table :data="items" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="user_name" label="操作人" width="110">
          <template #default="{ row }">{{ row.user_name || '系统' }}</template>
        </el-table-column>
        <el-table-column prop="operation_type" label="操作类型" width="180" />
        <el-table-column prop="operation_desc" label="操作内容" min-width="240" show-overflow-tooltip />
        <el-table-column prop="target_type" label="对象类型" width="110">
          <template #default="{ row }">{{ row.target_type || '—' }}</template>
        </el-table-column>
        <el-table-column label="时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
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
import { formatTime } from '../../utils/time'
import { onMounted, ref } from 'vue'
import { listLogs } from '../../api/admin'

const loading = ref(false)
const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const keyword = ref('')

const load = async () => {
  loading.value = true
  try {
    const params = { page: page.value, size: size.value }
    if (keyword.value) params.keyword = keyword.value
    const res = await listLogs(params)
    items.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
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
}
.pager {
  margin-top: 16px;
  justify-content: flex-end;
}
</style>
