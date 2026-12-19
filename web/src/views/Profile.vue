<template>
  <div>
    <el-card style="max-width: 560px">
      <template #header><span>个人信息</span><el-button v-if="store.auditStatus!=='APPROVED'" @click="router.push('/audit-status')">返回审核状态</el-button></template>
      <el-form :model="form" label-width="100px">
        <el-form-item label="登录账号">
          <el-input :model-value="user?.username" disabled />
        </el-form-item>
        <el-form-item label="身份">
          <el-input :model-value="roleLabel" disabled />
        </el-form-item>
        <el-form-item label="真实姓名">
          <el-input v-model="form.real_name" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-button type="primary" :loading="saving" @click="onSave">保存</el-button>
      </el-form>
      <template v-if="auditOrg">
        <el-divider>单位审核资料</el-divider>
        <el-alert v-if="!auditOrg.editable" title="申请加入已有单位，请由管理员核实单位信息" type="info" :closable="false" />
        <el-form label-width="110px">
          <el-form-item v-for="field in orgFields" :key="field.key" :label="field.label"><el-select v-if="field.key==='organization_type'" v-model="auditOrg.organization[field.key]" :disabled="!auditOrg.editable"><el-option v-for="(v,k) in ORG_TYPE_LABELS" :key="k" :label="v" :value="k" /></el-select><el-input v-else v-model="auditOrg.organization[field.key]" :disabled="!auditOrg.editable" /></el-form-item>
          <el-button v-if="auditOrg.editable" @click="saveOrg">保存单位审核资料</el-button>
        </el-form>
      </template>
      <el-divider>修改密码</el-divider>
      <el-alert v-if="user?.must_change_password" title="请修改初始密码后继续使用" type="warning" :closable="false" />
      <el-form label-width="100px">
        <el-form-item label="旧密码"><el-input v-model="password.old_password" type="password" show-password /></el-form-item>
        <el-form-item label="新密码"><el-input v-model="password.new_password" type="password" show-password /></el-form-item>
        <el-form-item label="确认新密码"><el-input v-model="confirmPassword" type="password" show-password /></el-form-item>
        <el-button :loading="changing" @click="changePassword">修改并重新登录</el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { computed, reactive, ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { updateProfile } from '../api/auth'
import { useUserStore } from '../store/user'
import request from '../api/request'
import { useRouter } from 'vue-router'
import { ORG_TYPE_LABELS, ROLE_LABELS } from '../utils/dict'

const store = useUserStore()
const saving = ref(false)
const changing = ref(false)
const auditOrg=ref(null)
const orgFields=[{key:'organization_name',label:'单位名称'},{key:'organization_type',label:'单位类型'},{key:'address',label:'地址'},{key:'introduction',label:'简介'},{key:'public_phone',label:'公开电话'},{key:'private_phone',label:'受保护电话'},{key:'contact_name',label:'联系人'},{key:'contact_phone',label:'联系人电话'}]
onMounted(async()=>{if(store.role==='LIAISON' && store.auditStatus!=='APPROVED'){try{auditOrg.value=(await request.get('/user/audit-organization')).data}catch(e){ElMessage.error(e.message)}}})
const saveOrg=async()=>{try{await request.put('/user/audit-organization',auditOrg.value.organization);ElMessage.success('单位资料已保存')}catch(e){ElMessage.error(e.message)}}
const router = useRouter()
const password = reactive({old_password:'', new_password:''})
const confirmPassword = ref('')
const changePassword = async () => {
  if (password.new_password !== confirmPassword.value) return ElMessage.warning('两次新密码不一致')
  changing.value=true
  try { await request.post('/user/password',password); store.logout(); router.push('/login'); ElMessage.success('密码已修改，请重新登录') }
  catch(e) { ElMessage.error(e.message) }
  finally { changing.value=false }
}
const user = computed(() => store.user)
const roleLabel = computed(() => ROLE_LABELS[store.role] || store.role)

const form = reactive({
  real_name: store.user?.real_name || '',
  phone: store.user?.phone || '',
  email: store.user?.email || ''
})

const onSave = async () => {
  saving.value = true
  try {
    const res = await updateProfile(form)
    store.setUser(res.data)
    ElMessage.success('保存成功')
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    saving.value = false
  }
}
</script>
