<template>
  <div>
    <el-card>
      <el-tabs v-model="tab" @tab-change="onTabChange">
        <el-tab-pane label="待审核" name="PENDING" />
        <el-tab-pane label="全部用户" name="" />
      </el-tabs>

      <div class="toolbar">
        <el-select v-model="roleFilter" placeholder="角色筛选" clearable style="width: 160px" @change="onSearch">
          <el-option v-for="(v, k) in ROLE_LABELS" :key="k" :label="v" :value="k" />
        </el-select>
        <el-input v-model="keyword" placeholder="搜索账号/姓名" clearable style="width: 220px" @keyup.enter="onSearch" />
        <el-button type="primary" @click="onSearch">查询</el-button>
      </div>

      <el-table :data="items" v-loading="loading">
        <el-table-column prop="username" label="账号" width="130" />
        <el-table-column prop="real_name" label="姓名" width="100" />
        <el-table-column label="角色" width="130">
          <template #default="{ row }">{{ ROLE_LABELS[row.role] || row.role }}</template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column label="账号状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 'DISABLED' ? 'danger' : 'success'" size="small">
              {{ row.status === 'DISABLED' ? '已禁用' : '正常' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="审核状态" width="95">
          <template #default="{ row }">
            <el-tag :type="auditTag(row.audit_status)">{{ AUDIT_LABELS[row.audit_status] || row.audit_status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="audit_remark" label="审核备注" min-width="120" show-overflow-tooltip />
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <template v-if="row.audit_status === 'PENDING'">
              <el-button type="success" size="small" @click="openAudit(row, 'APPROVED')">通过</el-button>
              <el-button type="danger" size="small" @click="openAudit(row, 'REJECTED')">驳回</el-button>
            </template>
            <el-button size="small" @click="openEdit(row)">编辑</el-button>
            <el-button type="warning" size="small" @click="openResetPwd(row)">重置密码</el-button>
          </template>
        </el-table-column>
      <el-table-column label="单位申请" width="110"><template #default="{row}"><el-button v-if="row.role==='LIAISON'" size="small" @click="viewUnit(row)">查看资料</el-button></template></el-table-column>
      </el-table>

      <el-pagination
        class="pager"
        layout="total, prev, pager, next"
        :total="total"
        :page-size="size"
        :current-page="page"
        @current-change="onPageChange"
      />
    </el-card>

    <!-- 审核对话框 -->
    <el-dialog v-model="auditVisible" :title="auditAction === 'APPROVED' ? '审核通过' : '审核驳回'" width="420px">
      <el-input v-model="auditRemark" type="textarea" :rows="3" placeholder="审核备注（驳回时建议填写原因）" />
      <template #footer>
        <el-button @click="auditVisible = false">取消</el-button>
        <el-button type="primary" :loading="auditing" @click="doAudit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 编辑用户信息对话框 -->
    <el-dialog v-model="editVisible" title="编辑用户信息" width="480px">
      <el-form ref="editFormRef" :model="editForm" :rules="editRules" label-width="80px">
        <el-form-item label="账号">
          <el-input :model-value="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="姓名" prop="real_name">
          <el-input v-model="editForm.real_name" placeholder="2-20个字符" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="editForm.phone" placeholder="11位手机号" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="editForm.email" placeholder="选填" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="editForm.role" :disabled="editIsAdmin || editIsSelf" style="width: 100%">
            <el-option v-for="o in ROLE_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
          </el-select>
          <div v-if="editIsAdmin || editIsSelf" class="form-tip">
            {{ editIsSelf ? '不能修改自己的角色' : '管理员角色不可修改' }}
          </div>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="editForm.status" :disabled="editIsSelf" style="width: 100%">
            <el-option label="正常" value="NORMAL" />
            <el-option label="禁用" value="DISABLED" />
          </el-select>
          <div v-if="editIsSelf" class="form-tip">不能禁用自己的账号</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="doEdit">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="unitVisible" title="申请加入的单位资料" width="680px">
      <el-descriptions v-if="unit" :column="1" border><el-descriptions-item v-for="(v,k) in unit" :key="k" :label="unitLabels[k] || k">{{ v || '—' }}</el-descriptions-item></el-descriptions>
      <el-empty v-else description="无单位加入申请" />
    </el-dialog>
    <!-- 重置密码对话框 -->
    <el-dialog v-model="pwdVisible" title="重置密码" width="420px">
      <el-alert
        type="info"
        :closable="false"
        show-icon
        title="重置后请将新密码告知该用户"
        class="pwd-alert"
      />
      <el-form ref="pwdFormRef" :model="pwdForm" :rules="pwdRules" label-width="80px">
        <el-form-item label="新密码" prop="new_password">
          <el-input v-model="pwdForm.new_password" type="password" show-password placeholder="至少6位，含字母和数字" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirm">
          <el-input v-model="pwdForm.confirm" type="password" show-password placeholder="再次输入新密码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="pwdVisible = false">取消</el-button>
        <el-button type="primary" :loading="resetting" @click="doResetPwd">确定重置</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import request from '../../api/request'
import { ElMessage } from 'element-plus'
import { auditUser, listUsers, resetUserPassword, updateUser } from '../../api/admin'
import { useUserStore } from '../../store/user'
import { ROLE_LABELS, AUDIT_LABELS } from '../../utils/dict'

const store = useUserStore()
const route = useRoute()

const ROLE_OPTIONS = [
  { value: 'LIAISON', label: '合作单位联络员' },
  { value: 'TEACHER', label: '教师' },
  { value: 'STUDENT', label: '学生' }
]

const loading = ref(false)
const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const tab = ref('PENDING')
const roleFilter = ref('')
const keyword = ref('')

const unitVisible=ref(false),unit=ref(null)
const unitLabels={organization_name:'单位名称',organization_type:'单位类型',address:'地址',introduction:'简介',public_phone:'公开电话',private_phone:'受保护电话',contact_phone:'联系人电话',contact_name:'联系人',status:'状态',id:'单位ID',organization_code:'单位编号',created_at:'创建时间'}
const viewUnit=async(row)=>{try{unit.value=(await request.get(`/admin/users/${row.id}/audit-organization`)).data;unitVisible.value=true}catch(e){ElMessage.error(e.message)}}
const auditVisible = ref(false)
const auditing = ref(false)
const auditAction = ref('')
const auditRemark = ref('')
const auditRow = ref(null)

const editVisible = ref(false)
const saving = ref(false)
const editFormRef = ref(null)
const editRow = ref(null)
const editIsAdmin = ref(false)
const editIsSelf = ref(false)
const editForm = reactive({ username: '', real_name: '', phone: '', email: '', role: '', status: 'NORMAL' })

const pwdVisible = ref(false)
const resetting = ref(false)
const pwdFormRef = ref(null)
const pwdRow = ref(null)
const pwdForm = reactive({ new_password: '', confirm: '' })

const auditTag = (s) => ({ PENDING: 'warning', APPROVED: 'success', REJECTED: 'danger' }[s] || 'info')

const validateRealName = (rule, value, cb) => {
  const v = (value || '').trim()
  if (!v) return cb(new Error('请输入姓名'))
  if (v.length < 2 || v.length > 20) return cb(new Error('姓名需为2-20个字符'))
  if (/^\d+$/.test(v)) return cb(new Error('姓名不能为纯数字'))
  cb()
}
const validatePhone = (rule, value, cb) => {
  if (!/^1[3-9]\d{9}$/.test(value || '')) return cb(new Error('手机号需为11位有效手机号'))
  cb()
}
const validateEmail = (rule, value, cb) => {
  const v = (value || '').trim()
  if (v && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) return cb(new Error('邮箱格式不正确'))
  cb()
}
const validateNewPwd = (rule, value, cb) => {
  if (!value) return cb(new Error('请输入新密码'))
  if (value.length < 6) return cb(new Error('密码至少6位'))
  if (!/[A-Za-z]/.test(value) || !/\d/.test(value)) return cb(new Error('密码需同时包含字母和数字'))
  cb()
}
const validateConfirm = (rule, value, cb) => {
  if (value !== pwdForm.new_password) return cb(new Error('两次输入不一致'))
  cb()
}

const editRules = {
  real_name: [{ validator: validateRealName, trigger: 'blur' }],
  phone: [{ validator: validatePhone, trigger: 'blur' }],
  email: [{ validator: validateEmail, trigger: 'blur' }]
}
const pwdRules = {
  new_password: [{ validator: validateNewPwd, trigger: 'blur' }],
  confirm: [{ validator: validateConfirm, trigger: 'blur' }]
}

const load = async () => {
  loading.value = true
  try {
    const params = { page: page.value, size: size.value, audit_status: tab.value || undefined }
    if (route.query.user_id) { params.user_id=route.query.user_id; delete params.audit_status }
    if (roleFilter.value) params.role = roleFilter.value
    if (keyword.value) params.keyword = keyword.value
    const res = await listUsers(params)
    items.value = res.data.items
    total.value = res.data.total
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

const onTabChange = () => {
  page.value = 1
  load()
}
const onSearch = () => {
  page.value = 1
  load()
}
const onPageChange = (p) => {
  page.value = p
  load()
}

const openAudit = (row, action) => {
  auditRow.value = row
  auditAction.value = action
  auditRemark.value = ''
  auditVisible.value = true
}

const doAudit = async () => {
  auditing.value = true
  try {
    await auditUser(auditRow.value.id, { result: auditAction.value, remark: auditRemark.value || null, expected_audit_round: auditRow.value.audit_round })
    ElMessage.success('审核完成')
    auditVisible.value = false
    load()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    auditing.value = false
  }
}

const openEdit = (row) => {
  editRow.value = row
  editIsAdmin.value = row.role === 'ADMIN'
  editIsSelf.value = row.id === store.userId
  editForm.username = row.username
  editForm.real_name = row.real_name
  editForm.phone = row.phone || ''
  editForm.email = row.email || ''
  editForm.role = row.role
  editForm.status = row.status || 'NORMAL'
  editVisible.value = true
}

const doEdit = async () => {
  await editFormRef.value.validate()
  saving.value = true
  try {
    const payload = {
      real_name: editForm.real_name.trim(),
      phone: editForm.phone,
      email: editForm.email.trim() || null
    }
    if (!editIsAdmin.value && !editIsSelf.value) {
      payload.role = editForm.role
      payload.status = editForm.status
    } else if (editIsAdmin.value) {
      // 管理员可被改状态，但角色不可改
      payload.status = editForm.status
    }
    await updateUser(editRow.value.id, payload)
    ElMessage.success('已更新')
    editVisible.value = false
    load()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    saving.value = false
  }
}

const openResetPwd = (row) => {
  pwdRow.value = row
  pwdForm.new_password = ''
  pwdForm.confirm = ''
  pwdVisible.value = true
}

const doResetPwd = async () => {
  await pwdFormRef.value.validate()
  resetting.value = true
  try {
    await resetUserPassword(pwdRow.value.id, { new_password: pwdForm.new_password })
    ElMessage.success(`已重置「${pwdRow.value.real_name}」的密码`)
    pwdVisible.value = false
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    resetting.value = false
  }
}

watch(()=>route.query.user_id,()=>{page.value=1;load()})
onMounted(load)
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}
.pager {
  margin-top: 16px;
  justify-content: flex-end;
}
.form-tip {
  font-size: 12px;
  color: #909399;
  line-height: 1.4;
  margin-top: 4px;
}
.pwd-alert {
  margin-bottom: 16px;
}
</style>
