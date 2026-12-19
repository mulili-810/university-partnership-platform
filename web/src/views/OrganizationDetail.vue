<template>
  <div>
    <el-card v-loading="loading">
      <template #header>
        <div class="header">
          <span>单位详情</span>
          <div>
            <el-button v-if="canEdit" type="primary" @click="onEdit">{{ editing ? '取消' : '编辑' }}</el-button>
            <el-button @click="$router.back()">返回</el-button>
          </div>
        </div>
      </template>

      <el-descriptions :column="2" border v-if="!editing">
        <el-descriptions-item label="单位名称">{{ org.organization_name }}</el-descriptions-item>
        <el-descriptions-item label="单位类型">{{ typeLabel }}</el-descriptions-item>
        <el-descriptions-item label="单位编号">{{ org.organization_code }}</el-descriptions-item>
        <el-descriptions-item label="公开电话">{{ org.public_phone || '—' }}</el-descriptions-item>
        <el-descriptions-item label="单位地址" :span="2">{{ org.address || '—' }}</el-descriptions-item>
        <el-descriptions-item label="联络人姓名">{{ org.contact_name || '—' }}</el-descriptions-item>
        <el-descriptions-item label="单位状态">{{ org.status === 'NORMAL' ? '正常' : '禁用' }}</el-descriptions-item>
        <el-descriptions-item label="单位简介" :span="2">{{ org.introduction || '—' }}</el-descriptions-item>
        <template v-if="isFull">
          <el-descriptions-item label="受保护电话">{{ org.private_phone || '—' }}</el-descriptions-item>
          <el-descriptions-item label="联络人电话">{{ org.contact_phone || '—' }}</el-descriptions-item>
        </template>
      </el-descriptions>

      <el-form v-else :model="form" label-width="120px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="单位名称"><el-input v-model="form.organization_name" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="单位类型">
              <el-select v-model="form.organization_type" style="width: 100%">
                <el-option v-for="t in orgTypes" :key="t.value" :label="t.label" :value="t.value" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="单位地址"><el-input v-model="form.address" /></el-form-item>
        <el-form-item label="单位简介"><el-input v-model="form.introduction" type="textarea" :rows="3" /></el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="公开电话"><el-input v-model="form.public_phone" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="受保护电话"><el-input v-model="form.private_phone" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="联络人姓名"><el-input v-model="form.contact_name" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联络人电话"><el-input v-model="form.contact_phone" /></el-form-item>
          </el-col>
        </el-row>
        <el-button type="primary" :loading="saving" @click="onSave">保存</el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getOrganization, updateOrganization, listOrgTypes } from '../api/organization'
import { useUserStore } from '../store/user'
import { ORG_TYPE_LABELS } from '../utils/dict'

const route = useRoute()
const store = useUserStore()
const loading = ref(false)
const saving = ref(false)
const editing = ref(false)
const org = ref({})
const orgTypes = ref([])
const form = reactive({})

const isFull = computed(() => 'contact_phone' in org.value)
const canEdit = computed(() => isFull.value && ['LIAISON', 'ADMIN'].includes(store.role))
const typeLabel = computed(() => ORG_TYPE_LABELS[org.value.organization_type] || org.value.organization_type)

const load = async () => {
  loading.value = true
  try {
    const res = await getOrganization(route.params.id)
    org.value = res.data
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

const onEdit = () => {
  if (editing.value) {
    editing.value = false
  } else {
    Object.assign(form, org.value)
    editing.value = true
  }
}

const onSave = async () => {
  saving.value = true
  try {
    await updateOrganization(route.params.id, form)
    ElMessage.success('保存成功')
    editing.value = false
    await load()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    saving.value = false
  }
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
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
