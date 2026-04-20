<template>
  <div class="profile-container">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card class="info-card">
          <div class="avatar-section">
            <el-avatar :size="100" class="user-avatar">
              {{ userStore.username.charAt(0).toUpperCase() }}
            </el-avatar>
            <div class="user-info">
              <h3 class="username">{{ userStore.username }}</h3>
              <el-tag :type="userStore.role === 'admin' ? 'danger' : 'primary'" size="large">
                {{ userStore.role === 'admin' ? '管理员' : '普通用户' }}
              </el-tag>
            </div>
          </div>
          <el-divider />
          <div class="stats-section">
            <div class="stat-item">
              <el-icon size="24" class="stat-icon"><Document /></el-icon>
              <div class="stat-text">
                <span class="stat-value">{{ userStatistics.total }}</span>
                <span class="stat-label">总分析次数</span>
              </div>
            </div>
            <div class="stat-item">
              <el-icon size="24" class="stat-icon success"><CircleCheck /></el-icon>
              <div class="stat-text">
                <span class="stat-value sentiment-positive">{{ userStatistics.positive_rate }}%</span>
                <span class="stat-label">积极占比</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card class="form-card">
          <template #header>
            <span>基本信息</span>
          </template>
          <el-form
            ref="infoFormRef"
            :model="infoForm"
            :rules="infoRules"
            label-width="100px"
            class="info-form"
          >
            <el-form-item label="用户名">
              <el-input v-model="infoForm.username" disabled />
            </el-form-item>
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="infoForm.email" placeholder="请输入邮箱地址" />
            </el-form-item>
            <el-form-item label="注册时间">
              <el-input v-model="infoForm.created_at" disabled />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="infoLoading" @click="updateInfo">
                <el-icon><Check /></el-icon>
                保存修改
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card class="form-card" style="margin-top: 20px;">
          <template #header>
            <span>修改密码</span>
          </template>
          <el-form
            ref="passwordFormRef"
            :model="passwordForm"
            :rules="passwordRules"
            label-width="100px"
            class="password-form"
          >
            <el-form-item label="新密码" prop="newPassword">
              <el-input
                v-model="passwordForm.newPassword"
                type="password"
                placeholder="请输入新密码"
                show-password
              />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input
                v-model="passwordForm.confirmPassword"
                type="password"
                placeholder="请再次输入新密码"
                show-password
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="passwordLoading" @click="updatePassword">
                <el-icon><Lock /></el-icon>
                修改密码
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useUserStore } from '@/store/user'
import { getStatistics } from '@/api/analysis'
import { updateUserInfo } from '@/api/auth'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()

const infoFormRef = ref(null)
const passwordFormRef = ref(null)
const infoLoading = ref(false)
const passwordLoading = ref(false)

const userStatistics = ref({
  total: 0,
  positive: 0,
  negative: 0,
  neutral: 0,
  positive_rate: 0,
  negative_rate: 0,
  neutral_rate: 0
})

const infoForm = reactive({
  username: '',
  email: '',
  created_at: ''
})

const passwordForm = reactive({
  newPassword: '',
  confirmPassword: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const infoRules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ]
}

const passwordRules = {
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度为6-20个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const fetchUserInfo = () => {
  if (userStore.userInfo) {
    infoForm.username = userStore.userInfo.username
    infoForm.email = userStore.userInfo.email
    infoForm.created_at = userStore.userInfo.created_at
  }
}

const fetchStatistics = async () => {
  try {
    const response = await getStatistics()
    userStatistics.value = {
      total: response.total,
      positive: response.positive,
      negative: response.negative,
      neutral: response.neutral,
      positive_rate: response.positive_rate,
      negative_rate: response.negative_rate,
      neutral_rate: response.neutral_rate
    }
  } catch (error) {
    console.error('Fetch statistics error:', error)
  }
}

const updateInfo = async () => {
  if (!infoFormRef.value) return
  
  await infoFormRef.value.validate(async (valid) => {
    if (valid) {
      infoLoading.value = true
      try {
        const response = await updateUserInfo({ email: infoForm.email })
        userStore.updateUserInfo(response.user)
        ElMessage.success('信息更新成功')
      } catch (error) {
        console.error('Update info error:', error)
      } finally {
        infoLoading.value = false
      }
    }
  })
}

const updatePassword = async () => {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      passwordLoading.value = true
      try {
        await updateUserInfo({ password: passwordForm.newPassword })
        ElMessage.success('密码修改成功')
        passwordForm.newPassword = ''
        passwordForm.confirmPassword = ''
      } catch (error) {
        console.error('Update password error:', error)
      } finally {
        passwordLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchUserInfo()
  fetchStatistics()
})
</script>

<style scoped>
.profile-container {
  padding: 0;
}

.info-card,
.form-card {
  border-radius: 8px;
}

.avatar-section {
  text-align: center;
  padding: 20px 0;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-size: 40px;
  color: #fff;
}

.user-info {
  margin-top: 15px;
}

.username {
  font-size: 20px;
  font-weight: bold;
  color: #303133;
  margin: 0 0 10px 0;
}

.stats-section {
  display: flex;
  justify-content: space-around;
  padding: 10px 0;
}

.stat-item {
  text-align: center;
}

.stat-icon {
  color: #409eff;
  margin-bottom: 8px;
}

.stat-icon.success {
  color: #67c23a;
}

.stat-value {
  display: block;
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  display: block;
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.info-form,
.password-form {
  max-width: 500px;
  padding: 20px 0;
}
</style>
