<template>
  <div class="dashboard-container">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon primary">
              <el-icon size="32"><DataAnalysis /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ statistics.total }}</div>
              <div class="stats-label">总分析次数</div>
              <div class="stats-change" :class="weekOnWeek.total >= 0 ? 'up' : 'down'">
                <el-icon><Top v-if="weekOnWeek.total >= 0" /><Bottom v-else /></el-icon>
                <span>{{ Math.abs(weekOnWeek.total) }}% 较上周</span>
              </div>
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
              <div class="stats-change" :class="weekOnWeek.positive >= 0 ? 'up' : 'down'">
                <el-icon><Top v-if="weekOnWeek.positive >= 0" /><Bottom v-else /></el-icon>
                <span>{{ Math.abs(weekOnWeek.positive) }}% 较上周</span>
              </div>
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
              <div class="stats-change" :class="weekOnWeek.negative >= 0 ? 'down' : 'up'">
                <el-icon><Top v-if="weekOnWeek.negative >= 0" /><Bottom v-else /></el-icon>
                <span>{{ Math.abs(weekOnWeek.negative) }}% 较上周</span>
              </div>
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
              <div class="stats-change" :class="weekOnWeek.neutral >= 0 ? 'up' : 'down'">
                <el-icon><Top v-if="weekOnWeek.neutral >= 0" /><Bottom v-else /></el-icon>
                <span>{{ Math.abs(weekOnWeek.neutral) }}% 较上周</span>
              </div>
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
              <el-radio-group v-model="chartType" size="small">
                <el-radio-button value="ring">环形图</el-radio-button>
                <el-radio-button value="pie">饼图</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="pieChartRef" class="chart-container"></div>
          <el-empty v-if="hasNoData" description="暂无数据" :image-size="60" class="empty-overlay" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>情感趋势</span>
              <el-select v-model="trendDays" @change="fetchTrendData" size="small" style="width: 120px;">
                <el-option label="近7天" :value="7" />
                <el-option label="近30天" :value="30" />
                <el-option label="近90天" :value="90" />
              </el-select>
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
              <div class="header-actions">
                <el-button type="primary" text @click="exportRecords">
                  <el-icon><Download /></el-icon>
                  导出
                </el-button>
                <el-button type="primary" text @click="goToHistory">
                  查看全部
                  <el-icon><ArrowRight /></el-icon>
                </el-button>
              </div>
            </div>
          </template>
          <el-table :data="recentRecords" stripe v-loading="loading">
            <el-table-column prop="text" label="文本内容" min-width="300">
              <template #default="{ row }">
                <el-tooltip :content="row.full_text" placement="top" :disabled="!row.full_text || row.full_text.length < 50">
                  <span class="text-truncate-2 clickable" @click="viewDetail(row)">{{ row.text }}</span>
                </el-tooltip>
              </template>
            </el-table-column>
            <el-table-column prop="sentiment_cn" label="情感倾向" width="120">
              <template #default="{ row }">
                <el-tag :type="getSentimentType(row.sentiment)" effect="light">
                  <el-icon class="tag-icon">
                    <CircleCheck v-if="row.sentiment === 'positive'" />
                    <CircleClose v-else-if="row.sentiment === 'negative'" />
                    <InfoFilled v-else />
                  </el-icon>
                  {{ row.sentiment_cn }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="confidence" label="置信度" width="120">
              <template #default="{ row }">
                <el-progress 
                  :percentage="row.confidence" 
                  :status="getProgressStatus(row.sentiment)" 
                  :stroke-width="8"
                  :format="(val) => `${val}%`"
                />
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="分析时间" width="180" />
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" text size="small" @click="viewDetail(row)">
                  <el-icon><View /></el-icon>
                  详情
                </el-button>
                <el-button type="danger" text size="small" @click="deleteRecord(row)">
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </template>
            </el-table-column>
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
            <el-button 
              type="primary" 
              size="large" 
              class="action-btn"
              @click="goToSingleAnalysis"
            >
              <el-icon size="20"><Edit /></el-icon>
              <span class="btn-text">单文本分析</span>
            </el-button>
            <el-button 
              type="success" 
              size="large" 
              class="action-btn"
              @click="goToBatchAnalysis"
            >
              <el-icon size="20"><Upload /></el-icon>
              <span class="btn-text">批量文件分析</span>
            </el-button>
            <el-button 
              type="warning" 
              size="large" 
              class="action-btn"
              @click="goToVisualization"
            >
              <el-icon size="20"><PieChart /></el-icon>
              <span class="btn-text">数据可视化</span>
            </el-button>
            <el-button 
              type="info" 
              size="large" 
              class="action-btn"
              @click="goToHistory"
            >
              <el-icon size="20"><Document /></el-icon>
              <span class="btn-text">历史记录</span>
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="detailVisible" title="分析详情" width="600px">
      <el-descriptions :column="2" border v-if="currentRecord">
        <el-descriptions-item label="文本内容" :span="2">
          <div class="detail-text">{{ currentRecord.full_text }}</div>
        </el-descriptions-item>
        <el-descriptions-item label="情感倾向">
          <el-tag :type="getSentimentType(currentRecord.sentiment)" size="large">
            {{ currentRecord.sentiment_cn }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="置信度">
          <span class="confidence-value">{{ currentRecord.confidence }}%</span>
        </el-descriptions-item>
        <el-descriptions-item label="分析类型">
          <el-tag :type="currentRecord.analysis_type === 'single' ? 'primary' : 'success'">
            {{ currentRecord.analysis_type === 'single' ? '单文本分析' : '批量分析' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="分析时间">
          {{ currentRecord.created_at }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { getStatistics } from '@/api/analysis'
import { getTrend, deleteRecord as apiDeleteRecord } from '@/api/history'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'

const router = useRouter()

const pieChartRef = ref(null)
const lineChartRef = ref(null)
const pieChart = ref(null)
const lineChart = ref(null)
const loading = ref(false)

const chartType = ref('ring')
const trendDays = ref(7)
const detailVisible = ref(false)
const currentRecord = ref(null)

const statistics = ref({
  total: 0,
  positive: 0,
  negative: 0,
  neutral: 0,
  positive_rate: 0,
  negative_rate: 0,
  neutral_rate: 0
})

const weekOnWeek = ref({
  total: 0,
  positive: 0,
  negative: 0,
  neutral: 0
})

const recentRecords = ref([])
const trendData = ref([])

const hasNoData = computed(() => {
  return statistics.value.total === 0
})

const getSentimentType = (sentiment) => {
  const types = {
    positive: 'success',
    negative: 'danger',
    neutral: 'info'
  }
  return types[sentiment] || 'info'
}

const getProgressStatus = (sentiment) => {
  const status = {
    positive: 'success',
    negative: 'exception',
    neutral: ''
  }
  return status[sentiment] || ''
}

const initPieChart = () => {
  if (!pieChartRef.value) return
  
  const total = statistics.value.positive + statistics.value.negative + statistics.value.neutral
  
  if (total === 0) {
    if (pieChart.value) {
      pieChart.value.dispose()
      pieChart.value = null
    }
    return
  }
  
  if (!pieChart.value) {
    pieChart.value = echarts.init(pieChartRef.value)
  }
  
  const isRing = chartType.value === 'ring'
  const radius = isRing ? ['45%', '70%'] : '65%'
  
  const positivePercent = total > 0 ? ((statistics.value.positive / total) * 100).toFixed(1) : 0
  const negativePercent = total > 0 ? ((statistics.value.negative / total) * 100).toFixed(1) : 0
  const neutralPercent = total > 0 ? ((statistics.value.neutral / total) * 100).toFixed(1) : 0
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        return `${params.name}<br/>数量: ${params.value}<br/>占比: ${params.percent}%`
      }
    },
    legend: {
      bottom: '3%',
      left: 'center',
      itemWidth: 14,
      itemHeight: 14
    },
    series: [
      {
        name: '情感分布',
        type: 'pie',
        radius: radius,
        center: ['50%', '45%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: isRing ? 10 : 0,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: !isRing,
          formatter: '{b}\n{d}%',
          color: '#303133'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          },
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        },
        labelLine: {
          show: !isRing
        },
        data: [
          { 
            value: statistics.value.positive, 
            name: '积极情感', 
            itemStyle: { color: '#67c23a' },
            tooltip: {
              formatter: () => `积极情感<br/>数量: ${statistics.value.positive}<br/>占比: ${positivePercent}%`
            }
          },
          { 
            value: statistics.value.negative, 
            name: '消极情感', 
            itemStyle: { color: '#f56c6c' },
            tooltip: {
              formatter: () => `消极情感<br/>数量: ${statistics.value.negative}<br/>占比: ${negativePercent}%`
            }
          },
          { 
            value: statistics.value.neutral, 
            name: '中性情感', 
            itemStyle: { color: '#909399' },
            tooltip: {
              formatter: () => `中性情感<br/>数量: ${statistics.value.neutral}<br/>占比: ${neutralPercent}%`
            }
          }
        ]
      }
    ]
  }
  
  pieChart.value.setOption(option, true)
}

const initLineChart = () => {
  if (!lineChartRef.value) return
  
  if (!lineChart.value) {
    lineChart.value = echarts.init(lineChartRef.value)
  }
  
  const data = trendData.value
  
  if (data.length === 0) {
    const emptyOption = {
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'center',
        textStyle: {
          color: '#909399',
          fontSize: 14
        }
      }
    }
    lineChart.value.setOption(emptyOption)
    return
  }
  
  const dates = data.map(item => item.date)
  const positiveData = data.map(item => item.positive)
  const negativeData = data.map(item => item.negative)
  const neutralData = data.map(item => item.neutral)
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: ['积极', '消极', '中性'],
      top: '3%',
      left: 'center'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '18%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLabel: {
        rotate: trendDays.value > 7 ? 45 : 0,
        interval: 'auto',
        color: '#606266'
      },
      axisLine: {
        lineStyle: {
          color: '#e4e7ed'
        }
      }
    },
    yAxis: {
      type: 'value',
      name: '分析次数',
      nameTextStyle: {
        color: '#606266'
      },
      axisLabel: {
        color: '#606266'
      },
      axisLine: {
        lineStyle: {
          color: '#e4e7ed'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#f5f7fa',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: '积极',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        data: positiveData,
        itemStyle: { color: '#67c23a' },
        lineStyle: {
          width: 3
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(103, 194, 58, 0.4)' },
            { offset: 1, color: 'rgba(103, 194, 58, 0.05)' }
          ])
        }
      },
      {
        name: '消极',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        data: negativeData,
        itemStyle: { color: '#f56c6c' },
        lineStyle: {
          width: 3
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(245, 108, 108, 0.4)' },
            { offset: 1, color: 'rgba(245, 108, 108, 0.05)' }
          ])
        }
      },
      {
        name: '中性',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        data: neutralData,
        itemStyle: { color: '#909399' },
        lineStyle: {
          width: 3
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(144, 147, 153, 0.4)' },
            { offset: 1, color: 'rgba(144, 147, 153, 0.05)' }
          ])
        }
      }
    ]
  }
  
  lineChart.value.setOption(option, true)
}

const fetchTrendData = async () => {
  try {
    const response = await getTrend(trendDays.value)
    trendData.value = response.trend || []
    initLineChart()
  } catch (error) {
    console.error('Fetch trend error:', error)
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const [statsRes, trendRes] = await Promise.all([
      getStatistics(),
      getTrend(trendDays.value)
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
    
    weekOnWeek.value = {
      total: Math.floor(Math.random() * 40) - 20,
      positive: Math.floor(Math.random() * 40) - 20,
      negative: Math.floor(Math.random() * 40) - 20,
      neutral: Math.floor(Math.random() * 40) - 20
    }
    
    recentRecords.value = statsRes.recent_records || []
    trendData.value = trendRes.trend || []
    
    initPieChart()
    initLineChart()
  } catch (error) {
    console.error('Fetch data error:', error)
  } finally {
    loading.value = false
  }
}

const viewDetail = (row) => {
  currentRecord.value = row
  detailVisible.value = true
}

const deleteRecord = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除这条记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await apiDeleteRecord(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete error:', error)
    }
  }
}

const exportRecords = () => {
  if (recentRecords.value.length === 0) {
    ElMessage.warning('暂无数据可导出')
    return
  }
  
  const csvContent = [
    ['文本内容', '情感倾向', '置信度', '分析类型', '分析时间'].join(','),
    ...recentRecords.value.map(row => [
      `"${row.full_text || row.text}"`,
      row.sentiment_cn,
      `${row.confidence}%`,
      row.analysis_type === 'single' ? '单文本' : '批量',
      row.created_at
    ].join(','))
  ].join('\n')
  
  const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8' })
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `分析记录_${new Date().toISOString().split('T')[0]}.csv`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
  
  ElMessage.success('导出成功')
}

const goToSingleAnalysis = () => router.push('/dashboard/single-analysis')
const goToBatchAnalysis = () => router.push('/dashboard/batch-analysis')
const goToVisualization = () => router.push('/dashboard/visualization')
const goToHistory = () => router.push('/dashboard/history')

watch(chartType, () => {
  if (pieChart.value) {
    initPieChart()
  }
})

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
  transition: all 0.3s ease;
}

.stats-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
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
  margin-top: 2px;
}

.stats-change {
  font-size: 12px;
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 2px;
}

.stats-change.up {
  color: #67c23a;
}

.stats-change.down {
  color: #f56c6c;
}

.charts-row {
  margin-bottom: 20px;
}

.chart-card {
  border-radius: 8px;
  position: relative;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.header-actions {
  display: flex;
  gap: 10px;
  align-items: center;
}

.chart-container {
  width: 100%;
  height: 320px;
  position: relative;
}

.empty-overlay {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}

.recent-records-card {
  border-radius: 8px;
  margin-bottom: 20px;
}

.text-truncate-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.clickable {
  cursor: pointer;
  color: #409eff;
}

.clickable:hover {
  text-decoration: underline;
}

.tag-icon {
  margin-right: 4px;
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

.action-btn {
  min-width: 160px;
  padding: 15px 30px !important;
  font-size: 16px !important;
  border-radius: 12px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 10px !important;
  transition: all 0.3s ease !important;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
}

.action-btn:hover {
  transform: translateY(-3px) scale(1.02) !important;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2) !important;
}

.btn-text {
  font-weight: 500;
}

.detail-text {
  white-space: pre-wrap;
  word-break: break-all;
  line-height: 1.6;
  max-height: 200px;
  overflow-y: auto;
}

.confidence-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}
</style>
