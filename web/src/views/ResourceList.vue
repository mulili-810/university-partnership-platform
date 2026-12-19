<template>
  <div>
    <el-card>
      <div class="toolbar">
        <el-input v-model="query.keyword" placeholder="搜索标题" clearable style="width: 220px" @keyup.enter="onSearch" />
        <el-select v-model="query.resource_type" placeholder="资源类型" clearable style="width: 150px" @change="onSearch">
          <el-option v-for="(v, k) in RESOURCE_TYPE_LABELS" :key="k" :label="v" :value="k" />
        </el-select>
        <el-button type="primary" @click="onSearch">查询</el-button>
        <div class="spacer" />
        <el-button v-if="canPublish" type="primary" @click="$router.push('/resources/new')">
          <el-icon><Plus /></el-icon>发布资源
        </el-button>
      </div>

      <el-table :data="items" v-loading="loading">
        <el-table-column label="标题" min-width="220" show-overflow-tooltip>
          <template #default="{ row }">
            <el-link type="primary" @click="$router.push(`/resources/${row.id}`)">{{ row.title }}</el-link>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="120">
          <template #default="{ row }">{{ RESOURCE_TYPE_LABELS[row.resource_type] || row.resource_type }}</template>
        </el-table-column>
        <el-table-column prop="organization_name" label="发布单位" min-width="180" show-overflow-tooltip />
        <el-table-column prop="publish_user_name" label="发布人" width="110" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTag(row.status)">{{ RESOURCE_STATUS_LABELS[row.status] || row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="$router.push(`/resources/${row.id}`)">详情</el-button>
            <template v-if="canOperate(row)">
              <el-button type="primary" link @click="$router.push(`/resources/${row.id}/edit`)">编辑</el-button>
              <el-button type="danger" link @click="onDelete(row)">删除</el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        class="pager"
        layout="total, prev, pager, next"
        :total="total"
        :page-size="query.size"
        :current-page="query.page"
        @current-change="onPageChange"
      />
    </el-card>
  </div>
</template>

<script setup>
import { formatTime } from '../utils/time'
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listResources, deleteResource } from '../api/resource'
import { RESOURCE_TYPE_LABELS, RESOURCE_STATUS_LABELS } from '../utils/dict'
import { useUserStore } from '../store/user'

const store = useUserStore()
const loading = ref(false)
const items = ref([])
const total = ref(0)
const query = reactive({ page: 1, size: 10, keyword: '', resource_type: '' })

const canPublish = computed(() => store.role === 'LIAISON' || store.role === 'ADMIN')
const canOperate = (row) => store.role === 'ADMIN' || row.publish_user_id === store.userId

const statusTag = (s) => ({ PUBLISHED: 'success', PAUSED: 'warning', ENDED: 'info' }[s] || 'info')

const load = async () => {
  loading.value = true
  try {
    const params = { page: query.page, size: query.size }
    if (query.keyword) params.keyword = query.keyword
    if (query.resource_type) params.resource_type = query.resource_type
    const res = await listResources(params)
    items.value = res.data.items
    total.value = res.data.total
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

const onSearch = () => {
  query.page = 1
  load()
}
const onPageChange = (p) => {
  query.page = p
  load()
}

const onDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除资源「${row.title}」吗？`, '提示', { type: 'warning' })
  } catch (e) {
    return
  }
  try {
    await deleteResource(row.id)
    ElMessage.success('删除成功')
    load()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

onMounted(load)
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}
.spacer {
  flex: 1;
}
.pager {
  margin-top: 16px;
  justify-content: flex-end;
}
</style>
