<template>
  <div>
    <el-card v-loading="loading">
      <template #header>
        <div class="header">
          <span>成果详情</span>
          <div>
            <el-button v-if="canOperate" type="primary" @click="$router.push(`/achievements/${achievement.id}/edit`)">编辑</el-button>
            <el-button v-if="canOperate" type="danger" @click="onDelete">删除</el-button>
            <el-button @click="$router.back()">返回</el-button>
          </div>
        </div>
      </template>

      <el-descriptions :column="2" border v-if="achievement.id">
        <el-descriptions-item label="标题" :span="2">{{ achievement.title }}</el-descriptions-item>
        <el-descriptions-item label="成果类型">{{ ACH_TYPE_LABELS[achievement.achievement_type] || achievement.achievement_type || '—' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="achievement.status === 'PUBLISHED' ? 'success' : 'info'">
            {{ ACH_STATUS_LABELS[achievement.status] || achievement.status }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="成果编号">{{ achievement.achievement_code }}</el-descriptions-item>
        <el-descriptions-item label="发布人">{{ achievement.publish_user_name || '—' }}</el-descriptions-item>
        <el-descriptions-item label="发布时间">{{ formatTime(achievement.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="成果描述" :span="2">{{ achievement.description || '—' }}</el-descriptions-item>
      </el-descriptions>

      <el-divider content-position="left">作者列表</el-divider>
      <el-table :data="achievement.authors || []" border style="max-width: 560px">
        <el-table-column type="index" label="序" width="60" />
        <el-table-column prop="real_name" label="姓名" />
        <el-table-column label="身份" width="120">
          <template #default="{ row }">{{ ROLE_LABELS[row.role] || row.role }}</template>
        </el-table-column>
        <el-table-column label="署名次序" width="120">
          <template #default="{ row }">{{ row.author_order === 1 ? '第一作者' : `第 ${row.author_order} 作者` }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { formatTime } from '../utils/time'
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAchievement, deleteAchievement } from '../api/achievement'
import { ACH_TYPE_LABELS, ACH_STATUS_LABELS } from '../utils/dict'
import { useUserStore } from '../store/user'

const ROLE_LABELS = { TEACHER: '教师', STUDENT: '学生', LIAISON: '联络员', ADMIN: '管理员' }

const route = useRoute()
const router = useRouter()
const store = useUserStore()
const loading = ref(false)
const achievement = ref({})

const canOperate = computed(() => store.role === 'ADMIN' || achievement.value.publish_user_id === store.userId)

const load = async () => {
  loading.value = true
  try {
    const res = await getAchievement(route.params.id)
    achievement.value = res.data
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

const onDelete = async () => {
  try {
    await ElMessageBox.confirm('确定删除该成果吗？', '提示', { type: 'warning' })
  } catch (e) {
    return
  }
  try {
    await deleteAchievement(achievement.value.id)
    ElMessage.success('删除成功')
    router.push('/achievements')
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
