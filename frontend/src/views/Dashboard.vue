<template>
  <div class="dashboard-container">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon positive">
              <el-icon size="32"><DataAnalysis /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ statistics.total }}</div>
              <div class="stats-label">总分析次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon success">
              <el-icon size="32"><CircleCheck /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value sentiment-positive">{{ statistics.positive_rate }}%</div>
              <div class="stats-label">积极情感占比</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon danger">
              <el-icon size="32"><CircleClose /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value sentiment-negative">{{ statistics.negative_rate }}%</div>
              <div class="stats-label">消极情感占比</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon info">
              <el-icon size="32"><InfoFilled /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value sentiment-neutral">{{ statistics.neutral_rate }}%</div>
              <div class="stats-label">中性情感占比</div>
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
              <span>情感分布</span>
            </div>
          </template>
          <div ref="pieChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>情感趋势（近7天）</span>
            </div>
          </template>
          <div ref="lineChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="recent-records-card">
          <template #header>
            <div class="card-header">
              <span>最近分析记录</span>
              <el-button type="primary" text @click="goToHistory">查看全部</el-button>
            </div>
          </template>
          <el-table :data="recentRecords" stripe v-loading="loading">
            <el-table-column prop="text" label="文本内容" min-width="300">
              <template #default="{ row }">
                <el-tooltip :content="row.full_text" placement="top" :disabled="row.text.length < 50">
                  <span class="text-truncate-2">{{ row.text }}</span>
                </el-tooltip>
              </template>
            </el-table-column>
            <el-table-column prop="sentiment_cn" label="情感倾向" width="120">
              <template #default="{ row }">
                <el-tag :type="getSentimentType(row.sentiment)">
                  {{ row.sentiment_cn }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="confidence" label="置信度" width="120">
              <template #default="{ row }">
                <span>{{ row.confidence }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="分析时间" width="180" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="quick-actions-row">
      <el-col :span="24">
        <el-card class="quick-actions-card">
          <template #header>
            <span>快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" size="large" @click="goToSingleAnalysis">
              <el-icon><Edit /></el-icon>
              单文本分析
            </el-button>
            <el-button type="success" size="large" @click="goToBatchAnalysis">
              <el-icon><Upload /></el-icon>
              批量文件分析
            </el-button>
            <el-button type="warning" size="large" @click="goToVisualization">
              <el-icon><PieChart /></el-icon>
              数据可视化
            </el-button>
            <el-button type="info" size="large" @click="goToHistory">
              <el-icon><Document /></el-icon>
              历史记录
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { getStatistics } from '@/api/analysis'
import { getTrend } from '@/api/history'
import * as echarts from 'echarts'

const router = useRouter()

const pieChartRef = ref(null)
const lineChartRef = ref(null)
const pieChart = ref(null)
const lineChart = ref(null)
const loading = ref(false)

const statistics = ref({
  total: 0,
  positive: 0,
  negative: 0,
  neutral: 0,
  positive_rate: 0,
  negative_rate: 0,
  neutral_rate: 0
})

const recentRecords = ref([])

const getSentimentType = (sentiment) => {
  const types = {
    positive: 'success',
    negative: 'danger',
    neutral: 'info'
  }
  return types[sentiment] || 'info'
}

const initPieChart = () => {
  if (!pieChartRef.value) return
  
  pieChart.value = echarts.init(pieChartRef.value)
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    legend: {
      bottom: '5%',
      left: 'center'
    },
    series: [
      {
        name: '情感分布',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: false
        },
        data: [
          { value: statistics.value.positive, name: '积极情感', itemStyle: { color: '#67c23a' } },
          { value: statistics.value.negative, name: '消极情感', itemStyle: { color: '#f56c6c' } },
          { value: statistics.value.neutral, name: '中性情感', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }
  
  pieChart.value.setOption(option)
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
      bottom: '5%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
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
        itemStyle: { color: '#67c23a' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(103, 194, 58, 0.3)' },
            { offset: 1, color: 'rgba(103, 194, 58, 0.05)' }
          ])
        }
      },
      {
        name: '消极',
        type: 'line',
        smooth: true,
        data: negativeData,
        itemStyle: { color: '#f56c6c' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(245, 108, 108, 0.3)' },
            { offset: 1, color: 'rgba(245, 108, 108, 0.05)' }
          ])
        }
      },
      {
        name: '中性',
        type: 'line',
        smooth: true,
        data: neutralData,
        itemStyle: { color: '#909399' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(144, 147, 153, 0.3)' },
            { offset: 1, color: 'rgba(144, 147, 153, 0.05)' }
          ])
        }
      }
    ]
  }
  
  lineChart.value.setOption(option)
}

const fetchData = async () => {
  loading.value = true
  try {
    const [statsRes, trendRes] = await Promise.all([
      getStatistics(),
      getTrend(7)
    ])
    
    statistics.value = {
      total: statsRes.total,
      positive: statsRes.positive,
      negative: statsRes.negative,
      neutral: statsRes.neutral,
      positive_rate: statsRes.positive_rate,
      negative_rate: statsRes.negative_rate,
      neutral_rate: statsRes.neutral_rate
    }
    
    recentRecords.value = statsRes.recent_records || []
    
    initPieChart()
    initLineChart(trendRes.trend || [])
  } catch (error) {
    console.error('Fetch data error:', error)
  } finally {
    loading.value = false
  }
}

const goToSingleAnalysis = () => router.push('/dashboard/single-analysis')
const goToBatchAnalysis = () => router.push('/dashboard/batch-analysis')
const goToVisualization = () => router.push('/dashboard/visualization')
const goToHistory = () => router.push('/dashboard/history')

onMounted(() => {
  fetchData()
  
  const handleResize = () => {
    pieChart.value?.resize()
    lineChart.value?.resize()
  }
  
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  pieChart.value?.dispose()
  lineChart.value?.dispose()
})
</script>

<style scoped>
.dashboard-container {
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

.stats-icon.positive {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.stats-icon.success {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  color: #fff;
}

.stats-icon.danger {
  background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%);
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

.chart-card {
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

.recent-records-card {
  border-radius: 8px;
  margin-bottom: 20px;
}

.quick-actions-row {
  margin-bottom: 20px;
}

.quick-actions-card {
  border-radius: 8px;
}

.quick-actions {
  display: flex;
  gap: 20px;
  justify-content: center;
  padding: 20px 0;
}

.quick-actions .el-button {
  padding: 15px 40px;
  font-size: 16px;
}

.text-truncate-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
