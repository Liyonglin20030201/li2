<template>
  <div class="system-settings-container">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card class="settings-card">
          <template #header>
            <span>数据清理</span>
          </template>
          <el-form :model="cleanForm" label-width="120px">
            <el-form-item label="清理类型">
              <el-select v-model="cleanForm.type" style="width: 200px;">
                <el-option label="系统日志" value="logs" />
                <el-option label="分析记录" value="analyses" />
                <el-option label="全部数据" value="all" />
              </el-select>
            </el-form-item>
            <el-form-item label="保留天数">
              <el-select v-model="cleanForm.days" style="width: 200px;">
                <el-option label="最近7天" :value="7" />
                <el-option label="最近30天" :value="30" />
                <el-option label="最近90天" :value="90" />
                <el-option label="最近180天" :value="180" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="danger" :loading="cleaning" @click="handleCleanData">
                <el-icon><Delete /></el-icon>
                执行清理
              </el-button>
              <el-text type="info" size="small" style="margin-left: 10px;">
                警告：此操作将删除指定天数之前的数据，不可恢复！
              </el-text>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card class="settings-card">
          <template #header>
            <span>系统信息</span>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="系统版本">
              v1.0.0
            </el-descriptions-item>
            <el-descriptions-item label="前端框架">
              Vue 3 + Element Plus + ECharts
            </el-descriptions-item>
            <el-descriptions-item label="后端框架">
              Flask + SnowNLP + Pandas
            </el-descriptions-item>
            <el-descriptions-item label="数据库">
              MySQL
            </el-descriptions-item>
            <el-descriptions-item label="支持文件格式">
              TXT、CSV、Excel (xlsx/xls)
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card class="settings-card">
          <template #header>
            <span>使用说明</span>
          </template>
          <el-alert title="功能介绍" type="info" :closable="false" style="margin-bottom: 15px;">
            <template #default>
              <ul style="margin: 0; padding-left: 20px;">
                <li><strong>单文本分析：</strong>输入一段文本，系统将分析其情感倾向（积极/消极/中性）并显示置信度</li>
                <li><strong>批量分析：</strong>上传TXT、CSV或Excel文件，系统将逐行分析并生成统计报表</li>
                <li><strong>历史记录：</strong>查看个人的分析记录，支持搜索、筛选和删除操作</li>
                <li><strong>数据可视化：</strong>使用图表直观展示情感分布和趋势变化</li>
              </ul>
            </template>
          </el-alert>
          <el-alert title="情感分析说明" type="success" :closable="false">
            <template #default>
              <ul style="margin: 0; padding-left: 20px;">
                <li><strong>积极情感：</strong>文本表达正面、满意、高兴等积极情绪</li>
                <li><strong>消极情感：</strong>文本表达负面、失望、愤怒等消极情绪</li>
                <li><strong>中性情感：</strong>文本没有明显的情感倾向或情感不明确</li>
              </ul>
            </template>
          </el-alert>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card class="settings-card">
          <template #header>
            <span>默认管理员账户</span>
          </template>
          <el-alert title="请及时修改默认密码！" type="warning" :closable="false">
            <template #default>
              <p>用户名：<code>admin</code></p>
              <p>密码：<code>admin123</code></p>
              <p style="margin-top: 10px;">首次登录后请立即修改密码，确保系统安全。</p>
            </template>
          </el-alert>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { cleanData } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const cleaning = ref(false)

const cleanForm = reactive({
  type: 'logs',
  days: 30
})

const handleCleanData = async () => {
  const typeNames = {
    logs: '系统日志',
    analyses: '分析记录',
    all: '全部数据'
  }
  
  try {
    await ElMessageBox.confirm(
      `确定要删除 ${cleanForm.days} 天之前的 ${typeNames[cleanForm.type]} 吗？此操作不可恢复！`,
      '警告',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    cleaning.value = true
    
    await cleanData({
      type: cleanForm.type,
      days: cleanForm.days
    })
    
    ElMessage.success('数据清理完成')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Clean data error:', error)
    }
  } finally {
    cleaning.value = false
  }
}
</script>

<style scoped>
.system-settings-container {
  padding: 0;
}

.settings-card {
  border-radius: 8px;
}
</style>
