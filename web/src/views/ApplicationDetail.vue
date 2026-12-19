<template>
  <div v-loading="loading">
    <el-card>
      <template #header>
        <div class="header">
          <span>申请详情</span>
          <div>
            <el-button @click="$router.back()">返回</el-button>
          </div>
        </div>
      </template>

      <el-descriptions :column="2" border v-if="app.id">
        <el-descriptions-item label="申请对象" :span="2">{{ app.target_title || '—' }}</el-descriptions-item>
        <el-descriptions-item label="对象类型">{{ TARGET_TYPE_LABELS[app.target_type] || app.target_type || '—' }}</el-descriptions-item>
        <el-descriptions-item label="申请状态">
          <el-tag :type="statusTag(app.status)">{{ APP_STATUS_LABELS[app.status] || app.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="申请人">{{ app.applicant_name || '—' }}</el-descriptions-item>
        <el-descriptions-item label="处理方">{{ app.processor_name || '—' }}</el-descriptions-item>
        <el-descriptions-item label="申请编号">{{ app.application_code }}</el-descriptions-item>
        <el-descriptions-item label="提交时间">{{ formatTime(app.created_at) }}</el-descriptions-item>
      </el-descriptions>

      <div v-if="canProcess" class="process-bar">
        <span class="process-label">处理申请：</span>
        <el-input v-model="processComment" type="textarea" :rows="2" placeholder="处理意见（可选）" style="max-width: 420px" />
        <el-button type="success" :loading="processing" @click="doProcess('ACCEPTED')">接受</el-button>
        <el-button type="danger" :loading="processing" @click="doProcess('REJECTED')">拒绝</el-button>
      </div>
    </el-card>

    <el-card style="margin-top: 16px">
      <template #header>
        <div class="header">
          <span>版本时间线（共 {{ app.versions?.length || 0 }} 个版本）</span>
          <el-tag v-if="latestVersion" type="primary" size="small">当前 V{{ latestVersion }}</el-tag>
        </div>
      </template>
      <el-timeline class="version-timeline">
        <el-timeline-item
          v-for="v in versionsDesc"
          :key="v.id"
          :timestamp="formatTime(v.submitted_at)"
          :type="v.is_latest ? 'primary' : 'info'"
          :hollow="!v.is_latest"
          placement="top"
        >
          <div class="version-item">
            <div class="version-head">
              <span class="version-no" :class="{ latest: v.is_latest }">V{{ v.version_number }}</span>
              <el-tag v-if="v.is_latest" type="primary" size="small" effect="dark">最新版本</el-tag>
              <el-tag v-if="v.process_result" :type="statusTag(v.process_result)" size="small">
                {{ APP_STATUS_LABELS[v.process_result] }}
              </el-tag>
              <el-tag v-else type="warning" size="small" effect="plain">待处理</el-tag>
            </div>
            <div class="version-content">{{ v.application_content }}</div>
            <div class="version-foot">
              <span v-if="v.processor_name">处理人：{{ v.processor_name }}</span>
              <span v-if="v.process_comment" class="version-comment">处理意见：{{ v.process_comment }}</span>
            </div>
          </div>
        </el-timeline-item>
      </el-timeline>
    </el-card>

    <el-card style="margin-top: 16px">
      <template #header>
        <span>站内消息</span>
      </template>
      <el-button v-if="hasMore" :loading="loadingOlder" @click="loadOlder">加载更早消息</el-button>
      <el-alert v-if="messageError" :title="messageError" type="error" /><el-button v-if="messageError" @click="loadMessages">重试</el-button>
      <div class="msg-box">
        <el-empty v-if="messages.length === 0" description="暂无消息" :image-size="60" />
        <div v-for="m in messages" :key="m.id" :class="['msg-row', m.sender_id === myId ? 'mine' : 'other']">
          <div class="msg-meta">
            <span class="msg-name">{{ m.sender_name }}</span>
            <span class="msg-time">{{ formatTime(m.created_at) }}</span>
          </div>
          <div class="msg-content">{{ m.content }}</div>
        </div>
      </div>
      <div class="msg-input">
        <el-input v-model="newMessage" placeholder="输入消息…" @keyup.enter="onSend" />
        <el-button type="primary" :loading="sending" @click="onSend">发送</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { formatTime } from '../utils/time'
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getApplication, processApplication, listMessages, sendMessage } from '../api/application'
import { APP_STATUS_LABELS, TARGET_TYPE_LABELS } from '../utils/dict'
import { useUserStore } from '../store/user'

const route = useRoute()
const store = useUserStore()
const loading = ref(false)
const app = ref({})
const messages = ref([])
const newMessage = ref('')
const processComment = ref('')
const processing = ref(false)
const sending = ref(false)

const myId = computed(() => store.userId)

// 版本时间线：倒序展示（最新在前），便于一眼看到当前版本
const versionsDesc = computed(() => {
  const vs = [...(app.value.versions || [])]
  return vs.sort((a, b) => (b.version_number || 0) - (a.version_number || 0))
})
const latestVersion = computed(() => {
  const latest = (app.value.versions || []).find((v) => v.is_latest)
  return latest ? latest.version_number : null
})

const statusTag = (s) => ({ PENDING: 'warning', ACCEPTED: 'success', REJECTED: 'danger' }[s] || 'info')
const canProcess = computed(
  () => app.value.status === 'PENDING' && (store.role === 'ADMIN' || store.userId === app.value.processor_id)
)

const load = async () => {
  loading.value = true
  try {
    const res = await getApplication(route.params.id)
    app.value = res.data
    await loadMessages()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

const hasMore = ref(false)
const loadingOlder = ref(false)
const messageError = ref('')
const loadOlder = async () => {
  if(!messages.value.length) return
  loadingOlder.value=true
  try { const res=await listMessages(route.params.id,{before_id:messages.value[0].id}); messages.value=[...res.data.items,...messages.value]; hasMore.value=res.data.has_more }
  catch(e){messageError.value=e.message}
  finally{loadingOlder.value=false}
}
const loadMessages = async () => {
  try {
    const after=messages.value.at(-1)?.id
    const res = await listMessages(route.params.id,after?{after_id:after}:{})
    if(after) messages.value.push(...res.data.items.filter(m=>!messages.value.some(x=>x.id===m.id)))
    else { messages.value=res.data.items; hasMore.value=res.data.has_more }
    messageError.value=""
  } catch (e) {
    messageError.value = e.message
  }
}

const doProcess = async (result) => {
  processing.value = true
  try {
    await processApplication(route.params.id, { result, comment: processComment.value || null, expected_version_id: app.value.current_version_id })
    ElMessage.success(result === 'ACCEPTED' ? '已接受该申请' : '已拒绝该申请')
    processComment.value = ''
    await load()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    processing.value = false
  }
}

const onSend = async () => {
  if (!newMessage.value.trim()) return
  const receiverId = myId.value === app.value.applicant_id ? app.value.processor_id : app.value.applicant_id
  sending.value = true
  try {
    await sendMessage(route.params.id, { content: newMessage.value.trim(), receiver_id: receiverId })
    newMessage.value = ''
    await loadMessages()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    sending.value = false
  }
}

let poll
onMounted(() => { load().catch(e=>ElMessage.error(e.message)); poll=setInterval(loadMessages,10000) })
onUnmounted(()=>clearInterval(poll))
</script>

<style scoped>
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.process-bar {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-top: 16px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}
.process-label {
  white-space: nowrap;
  line-height: 32px;
  color: #303133;
}
.muted {
  color: #c0c4cc;
}
.version-timeline {
  padding-left: 8px;
}
.version-item {
  padding: 6px 0;
}
.version-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}
.version-no {
  font-weight: 600;
  font-size: 15px;
  color: #606266;
}
.version-no.latest {
  color: #409eff;
}
.version-content {
  color: #303133;
  line-height: 1.6;
  word-break: break-all;
}
.version-foot {
  margin-top: 6px;
  font-size: 12px;
  color: #909399;
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}
.version-comment {
  color: #e6a23c;
}
.msg-box {
  max-height: 320px;
  overflow-y: auto;
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.msg-row {
  max-width: 70%;
  padding: 8px 12px;
  border-radius: 8px;
  background: #f4f4f5;
}
.msg-row.mine {
  align-self: flex-end;
  background: #ecf5ff;
}
.msg-meta {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
  display: flex;
  gap: 8px;
}
.msg-content {
  word-break: break-all;
  line-height: 1.5;
}
.msg-input {
  display: flex;
  gap: 12px;
  margin-top: 12px;
}
</style>
