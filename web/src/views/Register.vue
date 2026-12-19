<template>
  <div class="register-page">
    <el-card class="register-card">
      <div class="title">注册账号</div>
      <el-alert type="info" :closable="false" show-icon class="notice" title="请按各字段下方的要求填写，不合规将无法提交" />
      <el-form :model="form" label-position="top" :rules="rules" ref="formRef">
        <el-form-item label="注册身份" prop="role">
          <el-radio-group v-model="form.role">
            <el-radio-button value="TEACHER">教师</el-radio-button>
            <el-radio-button value="STUDENT">学生</el-radio-button>
            <el-radio-button value="LIAISON">合作单位联络员</el-radio-button>
          </el-radio-group>
        </el-form-item>

        <el-divider content-position="left">账号信息</el-divider>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="登录账号" prop="username">
              <el-input v-model="form.username" placeholder="3-20位字母、数字或下划线" />
              <div class="field-hint">3-20位，仅字母、数字、下划线</div>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="真实姓名" prop="real_name">
              <el-input v-model="form.real_name" placeholder="请输入真实姓名" />
              <div class="field-hint">2-20个字符，不能是纯数字或纯符号</div>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="密码" prop="password">
              <el-input v-model="form.password" type="password" show-password placeholder="至少6位，含字母和数字" />
              <div class="field-hint">至少6位，需同时含字母和数字</div>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="form.phone" maxlength="11" placeholder="11位手机号" />
              <div class="field-hint">必填，11位中国大陆手机号</div>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="选填" />
          <div class="field-hint">选填，需符合邮箱格式</div>
        </el-form-item>

        <template v-if="form.role === 'LIAISON'">
          <el-divider content-position="left">单位信息</el-divider>
          <el-row :gutter="12">
            <el-col :span="12">
              <el-form-item label="单位名称" prop="organization_name">
                <el-input v-model="form.organization_name" placeholder="请输入单位名称" />
                <div class="field-hint">2-50个字</div>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="单位类型" prop="organization_type">
                <el-select v-model="form.organization_type" placeholder="请选择" style="width: 100%">
                  <el-option v-for="t in orgTypes" :key="t.value" :label="t.label" :value="t.value" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item label="单位地址">
            <el-input v-model="form.address" />
          </el-form-item>
          <el-form-item label="单位简介">
            <el-input v-model="form.introduction" type="textarea" :rows="2" />
          </el-form-item>
          <el-row :gutter="12">
            <el-col :span="12">
              <el-form-item label="公开联系电话">
                <el-input v-model="form.public_phone" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="受保护联系电话">
                <el-input v-model="form.private_phone" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="12">
            <el-col :span="12">
              <el-form-item label="联络人姓名">
                <el-input v-model="form.contact_name" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="联络人电话">
                <el-input v-model="form.contact_phone" />
              </el-form-item>
            </el-col>
          </el-row>
        </template>

        <el-button type="primary" class="btn" :loading="loading" @click="onSubmit">提交注册</el-button>
        <el-button class="btn" @click="$router.push('/login')">返回登录</el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register } from '../api/auth'
import { listOrgTypes } from '../api/organization'

const router = useRouter()
const formRef = ref()
const loading = ref(false)
const orgTypes = ref([])

const form = reactive({
  role: 'STUDENT',
  username: '',
  real_name: '',
  password: '',
  phone: '',
  email: '',
  organization_name: '',
  organization_type: '',
  address: '',
  introduction: '',
  public_phone: '',
  private_phone: '',
  contact_name: '',
  contact_phone: ''
})

const validateRealName = (rule, value, callback) => {
  const v = (value || '').trim()
  if (!v) return callback()
  if (v.length < 2 || v.length > 20) return callback(new Error('姓名需为2-20个字符'))
  if (/^\d+$/.test(v) || /^[^\u4e00-\u9fa5A-Za-z0-9]+$/.test(v)) return callback(new Error('姓名不能为纯数字或纯符号'))
  callback()
}

const rules = {
  role: [{ required: true, message: '请选择身份', trigger: 'change' }],
  username: [
    { required: true, message: '请输入账号', trigger: 'blur' },
    { pattern: /^[A-Za-z0-9_]{3,20}$/, message: '账号需为3-20位字母、数字或下划线', trigger: 'blur' }
  ],
  real_name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { validator: validateRealName, trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { pattern: /^(?=.*[A-Za-z])(?=.*\d).{6,64}$/, message: '密码需至少6位且同时含字母和数字', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入11位有效手机号', trigger: 'blur' }
  ],
  email: [
    { type: 'email', message: '邮箱格式不正确', trigger: 'blur' }
  ],
  organization_name: [
    { required: true, message: '请输入单位名称', trigger: 'blur' },
    { min: 2, max: 50, message: '单位名称需为2-50个字', trigger: 'blur' }
  ],
  organization_type: [{ required: true, message: '请选择单位类型', trigger: 'change' }]
}

onMounted(async () => {
  try {
    const res = await listOrgTypes()
    orgTypes.value = res.data
  } catch (e) {
    // 忽略
  }
})

const onSubmit = async () => {
  await formRef.value.validate()
  loading.value = true
  try {
    // 过滤掉空字符串的选填字段，避免后端把 '' 当作已填写而触发长度校验
    const payload = {}
    Object.keys(form).forEach((k) => {
      const v = form[k]
      if (v !== '' && v !== null && v !== undefined) payload[k] = v
    })
    await register(payload)
    ElMessage.success('注册成功，系统预检通过，待管理员审核，请登录')
    router.push('/login')
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  padding: 40px 0;
  background: #f0f2f5;
}
.register-card {
  width: 640px;
  height: fit-content;
}
.title {
  font-size: 18px;
  font-weight: 500;
  text-align: center;
  margin-bottom: 16px;
}
.notice {
  margin-bottom: 16px;
}
.field-hint {
  font-size: 12px;
  color: #909399;
  line-height: 1.5;
  margin-top: 4px;
}
.btn {
  width: 100%;
  margin: 4px 0 0 0;
}
</style>
