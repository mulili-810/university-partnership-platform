<template>
  <div>
    <el-card>
      <template #header>
        <span>{{ isEdit ? '编辑成果' : '发布成果' }}</span>
      </template>

      <el-form :model="form" label-width="100px" style="max-width: 760px">
        <el-form-item label="成果标题" required>
          <el-input v-model="form.title" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="成果类型">
          <el-select v-model="form.achievement_type" placeholder="请选择" clearable style="width: 100%">
            <el-option v-for="(v, k) in ACH_TYPE_LABELS" :key="k" :label="v" :value="k" />
          </el-select>
        </el-form-item>
        <el-form-item label="成果描述">
          <el-input v-model="form.description" type="textarea" :rows="5" maxlength="4000" show-word-limit />
        </el-form-item>

        <el-divider content-position="left">作者（第 1 位为一作，顺序可调整）</el-divider>
        <el-form-item label="作者列表">
          <div class="author-box">
            <el-empty v-if="authors.length === 0" description="请添加作者" :image-size="60" />
            <div v-for="(a, i) in authors" :key="a.id" class="author-row">
              <span class="author-index">{{ i + 1 }}</span>
              <span class="author-name">{{ a.real_name }}</span>
              <span class="author-role">{{ ROLE_LABELS[a.role] || '' }}</span>
              <el-button size="small" :disabled="i === 0" @click="moveUp(i)">上移</el-button>
              <el-button size="small" :disabled="i === authors.length - 1" @click="moveDown(i)">下移</el-button>
              <el-button size="small" type="danger" @click="removeAuthor(i)">移除</el-button>
            </div>
          </div>
        </el-form-item>
        <el-form-item label="添加作者">
          <div class="add-row">
            <el-select
              v-model="selectedAuthor"
              filterable
              remote
              :remote-method="searchAuthors"
              :loading="searching"
              clearable
              placeholder="搜索教师/学生"
              style="flex: 1"
            >
              <el-option
                v-for="u in authorOptions"
                :key="u.id"
                :label="`${u.real_name}（${u.username}）`"
                :value="u"
                :disabled="authors.some((a) => a.id === u.id)"
              />
            </el-select>
            <el-button type="primary" @click="addAuthor">添加</el-button>
          </div>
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
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { createAchievement, updateAchievement, getAchievement } from '../api/achievement'
import { listUserOptions } from '../api/user'
import { ACH_TYPE_LABELS } from '../utils/dict'
import { useUserStore } from '../store/user'

const ROLE_LABELS = { TEACHER: '教师', STUDENT: '学生' }

const route = useRoute()
const router = useRouter()
const store = useUserStore()
const saving = ref(false)
const isEdit = computed(() => !!route.params.id)

const form = reactive({ title: '', achievement_type: '', description: '' })
const authorOptions = ref([])
const selectedAuthor = ref(null)
const authors = ref([])

const searching = ref(false)
let authorTimer
let searchSequence=0
const searchAuthors = (keyword) => {
  clearTimeout(authorTimer)
  const sequence=++searchSequence
  authorTimer=setTimeout(async () => { searching.value=true; try { const res=await listUserOptions({keyword}); if(sequence===searchSequence) authorOptions.value=res.data } catch(e){ElMessage.error(e.message)} finally{if(sequence===searchSequence) searching.value=false} },300)
}
onUnmounted(()=>clearTimeout(authorTimer))
const loadOptions = async () => {
  const res = await listUserOptions()
  authorOptions.value = res.data
}

const load = async () => {
  await loadOptions()
  if (!isEdit.value) {
    // 新建时默认本人为一作
    authors.value = [{ id: store.userId, real_name: store.realName, role: store.role }]
    return
  }
  const res = await getAchievement(route.params.id)
  form.title = res.data.title
  form.achievement_type = res.data.achievement_type || ''
  form.description = res.data.description || ''
  authors.value = (res.data.authors || []).map((a) => ({
    id: a.user_id,
    real_name: a.real_name,
    role: a.role
  }))
}

const addAuthor = () => {
  if (!selectedAuthor.value) return
  if (authors.value.some((a) => a.id === selectedAuthor.value.id)) {
    ElMessage.warning('该作者已在列表中')
    return
  }
  authors.value.push(selectedAuthor.value)
  selectedAuthor.value = null
}

const removeAuthor = (i) => {
  authors.value.splice(i, 1)
}

const moveUp = (i) => {
  if (i === 0) return
  ;[authors.value[i - 1], authors.value[i]] = [authors.value[i], authors.value[i - 1]]
}

const moveDown = (i) => {
  if (i === authors.value.length - 1) return
  ;[authors.value[i], authors.value[i + 1]] = [authors.value[i + 1], authors.value[i]]
}

const onSubmit = async () => {
  if (!form.title.trim()) return ElMessage.warning('请输入成果标题')
  if (authors.value.length === 0) return ElMessage.warning('请至少添加一位作者')
  saving.value = true
  try {
    const payload = {
      title: form.title.trim(),
      achievement_type: form.achievement_type || null,
      description: form.description || null,
      author_ids: authors.value.map((a) => a.id)
    }
    if (isEdit.value) {
      await updateAchievement(route.params.id, payload)
    } else {
      await createAchievement(payload)
    }
    ElMessage.success(isEdit.value ? '保存成功' : '发布成功')
    router.push('/achievements')
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.author-box {
  width: 100%;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  padding: 8px;
}
.author-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 4px;
  border-bottom: 1px dashed #ebeef5;
}
.author-row:last-child {
  border-bottom: none;
}
.author-index {
  width: 24px;
  height: 24px;
  line-height: 24px;
  text-align: center;
  background: #1890ff;
  color: #fff;
  border-radius: 50%;
  font-size: 13px;
  flex-shrink: 0;
}
.author-name {
  font-weight: 500;
  min-width: 80px;
}
.author-role {
  color: #909399;
  font-size: 13px;
  flex: 1;
}
.add-row {
  display: flex;
  gap: 12px;
  width: 100%;
}
</style>
