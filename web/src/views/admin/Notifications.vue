<template>
  <el-card><template #header>审核提醒 <el-tag>{{ info.unread || 0 }} 条未读</el-tag></template>
    <el-alert v-if="!info.smtp_enabled || !info.admin_email_configured" title="邮件提醒未启用：请配置 SMTP 和管理员邮箱" type="warning" :closable="false" />
    <p>后台最近检查：{{ info.worker_checked_at || '尚未运行' }}</p>
    <el-button @click="load">刷新</el-button>
    <el-table :data="info.items || []" v-loading="loading">
      <el-table-column prop="title" label="提醒" />
      <el-table-column label="状态"><template #default="{row}">{{ row.resolved ? '已处理' : row.is_read ? '已读' : '未读' }}</template></el-table-column>
      <el-table-column prop="email_status" label="邮件状态" />
      <el-table-column prop="last_error" label="发送异常" />
      <el-table-column label="操作"><template #default="{row}"><el-button @click="open(row)">查看审核</el-button></template></el-table-column>
    </el-table>
    <el-pagination :total="info.total || 0" :page-size="20" v-model:current-page="page" @current-change="load" layout="prev,pager,next" />
  </el-card>
</template>
<script setup>
import {ref,onMounted} from 'vue'
import {useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import request from '../../api/request'
const router=useRouter(), info=ref({}), page=ref(1), loading=ref(false)
const load=async()=>{loading.value=true;try{info.value=(await request.get('/admin/notifications',{params:{page:page.value}})).data}catch(e){ElMessage.error(e.message)}finally{loading.value=false}}
const open=async(row)=>{try{await request.post(`/admin/notifications/${row.id}/read`);router.push({path:'/admin/users',query:{user_id:row.subject_id}})}catch(e){ElMessage.error(e.message)}}
onMounted(load)
</script>
