<template>
  <div>
    <el-card>
      <div class="toolbar">
        <el-input v-model="query.keyword" placeholder="搜索单位名称" clearable style="width: 220px" @keyup.enter="onSearch" />
        <el-select v-model="query.org_type" placeholder="单位类型" clearable style="width: 160px" @change="onSearch">
          <el-option v-for="t in orgTypes" :key="t.value" :label="t.label" :value="t.value" />
        </el-select>
        <el-button type="primary" @click="onSearch">查询</el-button>
      </div>

      <el-table :data="items" v-loading="loading">
        <el-table-column prop="organization_name" label="单位名称" min-width="200" />
        <el-table-column label="类型" width="120">
          <template #default="{ row }">{{ ORG_TYPE_LABELS[row.organization_type] || row.organization_type }}</template>
        </el-table-column>
        <el-table-column prop="address" label="地址" min-width="180" show-overflow-tooltip />
        <el-table-column prop="public_phone" label="公开电话" width="150" />
        <el-table-column prop="contact_name" label="联络人" width="110" />
        <el-table-column label="操作" width="90" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="$router.push(`/organizations/${row.id}`)">详情</el-button>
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
import { onMounted, reactive, ref } from 'vue'
import { listOrganizations, listOrgTypes } from '../api/organization'
import { ORG_TYPE_LABELS } from '../utils/dict'

const loading = ref(false)
const items = ref([])
const total = ref(0)
const orgTypes = ref([])
const query = reactive({ page: 1, size: 10, keyword: '', org_type: '' })

const load = async () => {
  loading.value = true
  try {
    const params = { page: query.page, size: query.size }
    if (query.keyword) params.keyword = query.keyword
    if (query.org_type) params.org_type = query.org_type
    const res = await listOrganizations(params)
    items.value = res.data.items
    total.value = res.data.total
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

onMounted(async () => {
  try {
    const res = await listOrgTypes()
    orgTypes.value = res.data
  } catch (e) {
    // 忽略
  }
  load()
})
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
