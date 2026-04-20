<template>
  <div class="admin-dashboard-container">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon primary">
              <el-icon size="32"><User /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.statistics?.total_users || 0 }}</div>
              <div class="stats-label">总用户数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon success">
              <el-icon size="32"><UserFilled /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.statistics?.active_users || 0 }}</div>
              <div class="stats-label">活跃用户</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon warning">
              <el-icon size="32"><DataAnalysis /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.statistics?.total_analyses || 0 }}</div>
              <div class="stats-label">总分析次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon info">
              <el-icon size="32"><TrendCharts /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.statistics?.today_analyses || 0 }}</div>
              <div class="stats-label">今日分析</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>全局情感趋势（近30天）</span>
            </div>
          </template>
          <div ref="lineChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>情感分布统计</span>
            </div>
          </template>
          <div ref="pieChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-card class="list-card">
          <template #header>
            <div class="card-header">
              <span>最近注册用户</span>
              <el-button type="primary" text @click="goToUserManagement">查看全部</el-button>
            </div>
          </template>
          <el-table :data="dashboardData.recent_users || []" stripe>
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column prop="role" label="角色" width="100">
              <template #default="{ row }">
                <el-tag :type="row.role === 'admin' ? 'danger' : 'primary'" size="small">
                  {{ row.role === 'admin' ? '管理员' : '普通用户' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="注册时间" width="180" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="list-card">
          <template #header>
            <div class="card-header">
              <span>最近分析记录</span>
              <el-button type="primary" text @click="goToAnalysisManagement">查看全部</el-button>
            </div>
          </template>
          <el-table :data="dashboardData.recent_analyses || []" stripe>
            <el-table-column prop="username" label="用户" width="120" />
            <el-table-column prop="text" label="文本内容" min-width="200">
              <template #default="{ row }">
                <span class="text-truncate">{{ row.text }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="sentiment_cn" label="情感" width="80">
              <template #default="{ row }">
                <el-tag :type="getSentimentType(row.sentiment)" size="small">
                  {{ row.sentiment_cn }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="时间" width="160" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { getDashboard } from '@/api/admin'
import { getGlobalTrend } from '@/api/admin'
import * as echarts from 'echarts'

const router = useRouter()

const lineChartRef = ref(null)
const pieChartRef = ref(null)
const lineChart = ref(null)
const pieChart = ref(null)

const dashboardData = ref({
  statistics: {},
  recent_users: [],
  recent_analyses: []
})

const getSentimentType = (sentiment) => {
  const types = {
    positive: 'success',
    negative: 'danger',
    neutral: 'info'
  }
  return types[sentiment] || 'info'
}

const initLineChart = (trendData) => {
  if (!lineChartRef.value) return
  
  lineChart.value = echarts.init(lineChartRef.value)
  
  const dates = trendData.map(item => item.date)
  const positiveData = trendData.map(item => item.positive)
  const negativeData = trendData.map(item => item.negative)
  const neutralData = trendData.map(item => item.neutral)
  
  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['积极', '消极', '中性'],
      bottom: '0%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '12%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '积极',
        type: 'line',
        smooth: true,
        data: positiveData,
        itemStyle: { color: '#67c23a' }
      },
      {
        name: '消极',
        type: 'line',
        smooth: true,
        data: negativeData,
        itemStyle: { color: '#f56c6c' }
      },
      {
        name: '中性',
        type: 'line',
        smooth: true,
        data: neutralData,
        itemStyle: { color: '#909399' }
      }
    ]
  }
  
  lineChart.value.setOption(option)
}

const initPieChart = (stats) => {
  if (!pieChartRef.value) return
  
  pieChart.value = echarts.init(pieChartRef.value)
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: '5%',
      top: 'middle'
    },
    series: [
      {
        name: '情感分布',
        type: 'pie',
        radius: ['45%', '70%'],
        center: ['65%', '50%'],
        data: [
          { value: stats.positive_analyses || 0, name: '积极', itemStyle: { color: '#67c23a' } },
          { value: stats.negative_analyses || 0, name: '消极', itemStyle: { color: '#f56c6c' } },
          { value: stats.neutral_analyses || 0, name: '中性', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }
  
  pieChart.value.setOption(option)
}

const fetchDashboardData = async () => {
  try {
    const [dashboardRes, trendRes] = await Promise.all([
      getDashboard(),
      getGlobalTrend(30)
    ])
    
    dashboardData.value = dashboardRes
    
    initLineChart(trendRes.trend || [])
    initPieChart(dashboardRes.statistics || {})
  } catch (error) {
    console.error('Fetch dashboard data error:', error)
  }
}

const goToUserManagement = () => router.push('/admin/users')
const goToAnalysisManagement = () => router.push('/admin/analyses')

onMounted(() => {
  fetchDashboardData()
})

onUnmounted(() => {
  lineChart.value?.dispose()
  pieChart.value?.dispose()
})
</script>

<style scoped>
.admin-dashboard-container {
  padding: 0;
}

.stats-row {
  margin-bottom: 20px;
}

.stats-card {
  border-radius: 8px;
}

.stats-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stats-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stats-icon.primary {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  color: #fff;
}

.stats-icon.success {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  color: #fff;
}

.stats-icon.warning {
  background: linear-gradient(135deg, #e6a23c 0%, #ebb563 100%);
  color: #fff;
}

.stats-icon.info {
  background: linear-gradient(135deg, #909399 0%, #a6a9ad 100%);
  color: #fff;
}

.stats-info {
  flex: 1;
}

.stats-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stats-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.charts-row {
  margin-bottom: 20px;
}

.chart-card,
.list-card {
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.chart-container {
  width: 100%;
  height: 320px;
}

.text-truncate {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  display: block;
}
</style>
