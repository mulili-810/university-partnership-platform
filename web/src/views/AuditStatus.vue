<template>
  <div class="page">
    <el-card class="card">
      <el-result
        v-if="auditStatus === 'PENDING'"
        icon="info"
        title="账号审核中"
        sub-title="系统预检通过，等待管理员审核。超过2小时系统会提醒管理员，期间不会自动放行。"
      />
      <el-result
        v-else-if="auditStatus === 'REJECTED'"
        icon="error"
        title="审核未通过"
        :sub-title="'驳回原因：' + (user?.audit_remark || '未填写')"
      />
      <el-result v-else icon="success" title="审核已通过" sub-title="即将进入系统" />
      <div class="actions">
        <el-button @click="router.push('/profile')">修改审核资料</el-button>
        <el-button v-if="auditStatus === 'REJECTED'" type="primary" @click="onResubmit">重新提交审核</el-button>
        <el-button @click="onLogout">退出登录</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../store/user'
import { resubmit } from '../api/auth'

const router = useRouter()
const store = useUserStore()
const auditStatus = computed(() => store.auditStatus)
const user = computed(() => store.user)

let timer
onMounted(() => { timer=setInterval(async () => { try { await store.fetchMe(); if(store.auditStatus==='APPROVED') router.replace('/dashboard') } catch(e) { ElMessage.error(e.message) } },15000) })
onUnmounted(() => clearInterval(timer))

const onResubmit = async () => {
  try {
    const res = await resubmit()
    store.setUser(res.data)
    ElMessage.success('已重新提交审核')
  } catch (e) {
    ElMessage.error(e.message)
  }
}

const onLogout = () => {
  store.logout()
  router.push('/login')
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f2f5;
}
.card {
  width: 480px;
}
.actions {
  text-align: center;
  margin-top: 8px;
}
</style>
