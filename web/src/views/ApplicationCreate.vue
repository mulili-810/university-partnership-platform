<template>
  <div>
    <el-card>
      <template #header>
        <span>发起合作申请</span>
      </template>

      <el-form label-width="110px" style="max-width: 720px">
        <el-form-item label="申请对象类型">
          <el-radio-group v-model="targetType">
            <el-radio-button value="resource">合作资源</el-radio-button>
            <el-radio-button value="achievement">科研成果</el-radio-button>
          </el-radio-group>
        </el-form-item>

        <el-form-item :label="targetType === 'resource' ? '选择资源' : '选择成果'">
          <el-select
            v-model="targetId"
            filterable
            :placeholder="targetType === 'resource' ? '请选择合作资源' : '请选择科研成果'"
            style="width: 100%"
          >
            <el-option
              v-for="t in targets"
              :key="t.id"
              :label="targetType === 'resource' ? t.title : t.title"
              :value="t.id"
            >
              <span>{{ t.title }}</span>
              <span class="opt-sub">{{ targetType === 'resource' ? t.organization_name : t.publish_user_name }}</span>
            </el-option>
          </el-select>
        </el-form-item>

        <el-form-item label="申请内容" required>
          <el-input
            v-model="content"
            type="textarea"
            :rows="6"
            maxlength="4000"
            show-word-limit
            placeholder="请说明合作意向、个人/单位情况、预期合作内容等"
          />
        </el-form-item>

        <el-alert type="info" :closable="false" show-icon class="tip">
          对同一对象重复提交不会创建新申请，而是新增一个版本，原处理记录仍保留在版本历史中。
        </el-alert>

        <el-form-item style="margin-top: 16px">
          <el-button type="primary" :loading="saving" @click="onSubmit">提交申请</el-button>
          <el-button @click="$router.back()">返回</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { createApplication } from '../api/application'
import { listResources } from '../api/resource'
import { listAchievements } from '../api/achievement'

const router = useRouter()
const saving = ref(false)
const targetType = ref('resource')
const targetId = ref(null)
const content = ref('')
const targets = ref([])

const loadTargets = async () => {
  targetId.value = null
  targets.value = []
  try {
    if (targetType.value === 'resource') {
      const res = await listResources({ page: 1, size: 100 })
      targets.value = res.data.items
    } else {
      const res = await listAchievements({ page: 1, size: 100 })
      targets.value = res.data.items
    }
  } catch (e) {
    // 忽略
  }
}

watch(targetType, loadTargets)

const onSubmit = async () => {
  if (!targetId.value) return ElMessage.warning('请选择申请对象')
  if (!content.value.trim()) return ElMessage.warning('请填写申请内容')
  saving.value = true
  try {
    const payload = { application_content: content.value.trim() }
    if (targetType.value === 'resource') {
      payload.resource_id = targetId.value
    } else {
      payload.achievement_id = targetId.value
    }
    await createApplication(payload)
    ElMessage.success('申请提交成功')
    router.push('/applications')
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    saving.value = false
  }
}

onMounted(loadTargets)
</script>

<style scoped>
.opt-sub {
  float: right;
  color: #909399;
  font-size: 12px;
}
.tip {
  margin-top: 4px;
}
</style>
