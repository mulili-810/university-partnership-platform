<template>
  <div>
    <el-card>
      <template #header>
        <span>{{ isEdit ? '编辑资源' : '发布资源' }}</span>
      </template>

      <el-form :model="form" label-width="100px" style="max-width: 720px">
        <el-form-item label="资源类型" required>
          <el-select v-model="form.resource_type" placeholder="请选择" style="width: 100%">
            <el-option v-for="(v, k) in RESOURCE_TYPE_LABELS" :key="k" :label="v" :value="k" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题" required>
          <el-input v-model="form.title" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="资源描述">
          <el-input v-model="form.description" type="textarea" :rows="5" maxlength="4000" show-word-limit />
        </el-form-item>
        <el-form-item label="相关要求">
          <el-input v-model="form.requirements" type="textarea" :rows="3" maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="saving" @click="onSubmit">提交</el-button>
          <el-button @click="$router.back()">返回</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { createResource, updateResource, getResource } from '../api/resource'
import { RESOURCE_TYPE_LABELS } from '../utils/dict'

const route = useRoute()
const router = useRouter()
const saving = ref(false)
const isEdit = computed(() => !!route.params.id)
const form = reactive({ resource_type: '', title: '', description: '', requirements: '' })

const load = async () => {
  if (!isEdit.value) return
  const res = await getResource(route.params.id)
  form.resource_type = res.data.resource_type
  form.title = res.data.title
  form.description = res.data.description || ''
  form.requirements = res.data.requirements || ''
}

const onSubmit = async () => {
  if (!form.resource_type) return ElMessage.warning('请选择资源类型')
  if (!form.title.trim()) return ElMessage.warning('请输入标题')
  saving.value = true
  try {
    const payload = { ...form, title: form.title.trim() }
    if (isEdit.value) {
      await updateResource(route.params.id, payload)
    } else {
      await createResource(payload)
    }
    ElMessage.success(isEdit.value ? '保存成功' : '发布成功')
    router.push('/resources')
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>
