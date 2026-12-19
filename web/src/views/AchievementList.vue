<template>
  <div>
    <el-card>
      <div class="toolbar">
        <el-input v-model="query.keyword" placeholder="搜索标题" clearable style="width: 220px" @keyup.enter="onSearch" />
        <el-select v-model="query.achievement_type" placeholder="成果类型" clearable style="width: 150px" @change="onSearch">
          <el-option v-for="(v, k) in ACH_TYPE_LABELS" :key="k" :label="v" :value="k" />
        </el-select>
        <el-button type="primary" @click="onSearch">查询</el-button>
        <div class="spacer" />
        <el-button v-if="canPublish" type="primary" @click="$router.push('/achievements/new')">
          <el-icon><Plus /></el-icon>发布成果
        </el-button>
      </div>

      <el-table :data="items" v-loading="loading">
        <el-table-column label="标题" min-width="240" show-overflow-tooltip>
          <template #default="{ row }">
            <el-link type="primary" @click="$router.push(`/achievements/${row.id}`)">{{ row.title }}</el-link>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="120">
          <template #default="{ row }">{{ ACH_TYPE_LABELS[row.achievement_type] || row.achievement_type || '—' }}</template>
        </el-table-column>
        <el-table-column label="作者" min-width="180" show-overflow-tooltip>
          <template #default="{ row }">
            {{ (row.authors || []).map((a) => a.real_name).join('、') || '—' }}
          </template>
        </el-table-column>
        <el-table-column prop="publish_user_name" label="发布人" width="110" />
        <el-table-column label="发布时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="$router.push(`/achievements/${row.id}`)">详情</el-button>
            <template v-if="canOperate(row)">
              <el-button type="primary" link @click="$router.push(`/achievements/${row.id}/edit`)">编辑</el-button>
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
import { listAchievements, deleteAchievement } from '../api/achievement'
import { ACH_TYPE_LABELS } from '../utils/dict'
import { useUserStore } from '../store/user'

const store = useUserStore()
const loading = ref(false)
const items = ref([])
const total = ref(0)
const query = reactive({ page: 1, size: 10, keyword: '', achievement_type: '' })

const canPublish = computed(() => ['TEACHER', 'STUDENT', 'ADMIN'].includes(store.role))
const canOperate = (row) => store.role === 'ADMIN' || row.publish_user_id === store.userId

const load = async () => {
  loading.value = true
  try {
    const params = { page: query.page, size: query.size }
    if (query.keyword) params.keyword = query.keyword
    if (query.achievement_type) params.achievement_type = query.achievement_type
    const res = await listAchievements(params)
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
    await ElMessageBox.confirm(`确定删除成果「${row.title}」吗？`, '提示', { type: 'warning' })
  } catch (e) {
    return
  }
  try {
    await deleteAchievement(row.id)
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
