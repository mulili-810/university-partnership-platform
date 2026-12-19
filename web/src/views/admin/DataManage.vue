<template>
  <div>
    <el-card>
      <el-tabs v-model="tab">
        <el-tab-pane label="合作单位" name="organizations" />
        <el-tab-pane label="合作资源" name="resources" />
        <el-tab-pane label="科研成果" name="achievements" />
      </el-tabs>

      <div class="toolbar">
        <el-input v-model="keyword" placeholder="搜索名称" clearable style="width: 220px" @keyup.enter="onSearch" />
        <el-button type="primary" @click="onSearch">查询</el-button>
      </div>

      <!-- 单位 -->
      <el-table v-if="tab === 'organizations'" :data="items" v-loading="loading">
        <el-table-column prop="organization_name" label="单位名称" min-width="200" show-overflow-tooltip />
        <el-table-column label="类型" width="120">
          <template #default="{ row }">{{ ORG_TYPE_LABELS[row.organization_type] || row.organization_type }}</template>
        </el-table-column>
        <el-table-column prop="contact_name" label="联络人" width="110" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'NORMAL' ? 'success' : 'info'">{{ row.status === 'NORMAL' ? '正常' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/organizations/${row.id}`)">详情/编辑</el-button>
            <el-button v-if="row.status === 'NORMAL'" type="danger" size="small" @click="toggleOrg(row, 'DISABLED')">禁用</el-button>
            <el-button v-else type="success" size="small" @click="toggleOrg(row, 'NORMAL')">启用</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 资源 -->
      <el-table v-if="tab === 'resources'" :data="items" v-loading="loading">
        <el-table-column prop="title" label="标题" min-width="220" show-overflow-tooltip />
        <el-table-column label="类型" width="120">
          <template #default="{ row }">{{ RESOURCE_TYPE_LABELS[row.resource_type] || row.resource_type }}</template>
        </el-table-column>
        <el-table-column prop="organization_name" label="发布单位" min-width="160" show-overflow-tooltip />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="resStatusTag(row.status)">{{ RESOURCE_STATUS_LABELS[row.status] || row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/resources/${row.id}/edit`)">编辑</el-button>
            <el-dropdown @command="(s) => setResStatus(row, s)">
              <el-button size="small">调整状态<el-icon><ArrowDown /></el-icon></el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="PUBLISHED">已发布</el-dropdown-item>
                  <el-dropdown-item command="PAUSED">已暂停</el-dropdown-item>
                  <el-dropdown-item command="ENDED">已结束</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <!-- 成果 -->
      <el-table v-if="tab === 'achievements'" :data="items" v-loading="loading">
        <el-table-column prop="title" label="标题" min-width="220" show-overflow-tooltip />
        <el-table-column label="类型" width="120">
          <template #default="{ row }">{{ ACH_TYPE_LABELS[row.achievement_type] || row.achievement_type || '—' }}</template>
        </el-table-column>
        <el-table-column prop="publish_user_name" label="发布人" width="110" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'PUBLISHED' ? 'success' : 'info'">{{ ACH_STATUS_LABELS[row.status] || row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/achievements/${row.id}/edit`)">编辑</el-button>
            <el-button v-if="row.status === 'PUBLISHED'" type="danger" size="small" @click="setAchStatus(row, 'HIDDEN')">隐藏</el-button>
            <el-button v-else type="success" size="small" @click="setAchStatus(row, 'PUBLISHED')">发布</el-button>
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
import { onMounted, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import {
  listAllOrganizations, toggleOrganization,
  listAllResources, setResourceStatus,
  listAllAchievements, setAchievementStatus
} from '../../api/admin'
import {
  ORG_TYPE_LABELS, RESOURCE_TYPE_LABELS, RESOURCE_STATUS_LABELS,
  ACH_TYPE_LABELS, ACH_STATUS_LABELS
} from '../../utils/dict'

const tab = ref('organizations')
const loading = ref(false)
const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const keyword = ref('')

const resStatusTag = (s) => ({ PUBLISHED: 'success', PAUSED: 'warning', ENDED: 'info' }[s] || 'info')

const load = async () => {
  loading.value = true
  try {
    const params = { page: page.value, size: size.value }
    if (keyword.value) params.keyword = keyword.value
    let res
    if (tab.value === 'organizations') res = await listAllOrganizations(params)
    else if (tab.value === 'resources') res = await listAllResources(params)
    else res = await listAllAchievements(params)
    items.value = res.data.items
    total.value = res.data.total
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

watch(tab, () => {
  page.value = 1
  load()
})

const onSearch = () => {
  page.value = 1
  load()
}
const onPageChange = (p) => {
  page.value = p
  load()
}

const toggleOrg = async (row, status) => {
  try {
    await toggleOrganization(row.id, status)
    ElMessage.success('已更新')
    load()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

const setResStatus = async (row, status) => {
  try {
    await setResourceStatus(row.id, status)
    ElMessage.success('已更新')
    load()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

const setAchStatus = async (row, status) => {
  try {
    await setAchievementStatus(row.id, status)
    ElMessage.success('已更新')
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
  margin: 16px 0;
}
.pager {
  margin-top: 16px;
  justify-content: flex-end;
}
</style>
