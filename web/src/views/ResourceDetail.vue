<template>
  <div>
    <el-card v-loading="loading">
      <template #header>
        <div class="header">
          <span>资源详情</span>
          <div>
            <el-button v-if="canOperate" type="primary" @click="$router.push(`/resources/${resource.id}/edit`)">编辑</el-button>
            <el-button v-if="canOperate" type="danger" @click="onDelete">删除</el-button>
            <el-button @click="$router.back()">返回</el-button>
          </div>
        </div>
      </template>

      <el-descriptions :column="2" border v-if="resource.id">
        <el-descriptions-item label="标题" :span="2">{{ resource.title }}</el-descriptions-item>
        <el-descriptions-item label="资源类型">{{ RESOURCE_TYPE_LABELS[resource.resource_type] || resource.resource_type }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusTag(resource.status)">{{ RESOURCE_STATUS_LABELS[resource.status] || resource.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="发布单位">{{ resource.organization_name || '—' }}</el-descriptions-item>
        <el-descriptions-item label="发布人">{{ resource.publish_user_name || '—' }}</el-descriptions-item>
        <el-descriptions-item label="资源编号">{{ resource.resource_code }}</el-descriptions-item>
        <el-descriptions-item label="发布时间">{{ formatTime(resource.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="资源描述" :span="2">{{ resource.description || '—' }}</el-descriptions-item>
        <el-descriptions-item label="相关要求" :span="2">{{ resource.requirements || '—' }}</el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup>
import { formatTime } from '../utils/time'
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getResource, deleteResource } from '../api/resource'
import { RESOURCE_TYPE_LABELS, RESOURCE_STATUS_LABELS } from '../utils/dict'
import { useUserStore } from '../store/user'

const route = useRoute()
const router = useRouter()
const store = useUserStore()
const loading = ref(false)
const resource = ref({})

const canOperate = computed(() => store.role === 'ADMIN' || resource.value.publish_user_id === store.userId)
const statusTag = (s) => ({ PUBLISHED: 'success', PAUSED: 'warning', ENDED: 'info' }[s] || 'info')

const load = async () => {
  loading.value = true
  try {
    const res = await getResource(route.params.id)
    resource.value = res.data
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

const onDelete = async () => {
  try {
    await ElMessageBox.confirm('确定删除该资源吗？', '提示', { type: 'warning' })
  } catch (e) {
    return
  }
  try {
    await deleteResource(resource.value.id)
    ElMessage.success('删除成功')
    router.push('/resources')
  } catch (e) {
    ElMessage.error(e.message)
  }
}

onMounted(load)
</script>

<style scoped>
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
