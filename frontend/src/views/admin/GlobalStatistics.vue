<template>
  <div class="global-statistics-container">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>全局情感趋势图</span>
              <el-select v-model="trendDays" @change="fetchTrendData" style="width: 120px;">
                <el-option label="近7天" :value="7" />
                <el-option label="近30天" :value="30" />
                <el-option label="近90天" :value="90" />
              </el-select>
            </div>
          </template>
          <div ref="trendChartRef" class="chart-container-large"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>情感分布饼图</span>
          </template>
          <div ref="pieChartRef" class="chart-container-large"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>情感分布柱状图</span>
          </template>
          <div ref="barChartRef" class="chart-container-large"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>用户增长趋势（近30天）</span>
          </template>
          <div ref="userTrendChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>今日数据概览</span>
          </template>
          <el-table :data="todayStats" style="width: 100%">
            <el-table-column prop="name" label="指标" width="150" />
            <el-table-column prop="value" label="数值">
              <template #default="{ row }">
                <span :class="row.type">{{ row.value }}</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { getDashboard, getGlobalTrend } from '@/api/admin'
import * as echarts from 'echarts'

const trendDays = ref(30)

const dashboardData = ref({
  statistics: {},
  recent_users: [],
  recent_analyses: []
})

const trendData = ref([])

const trendChartRef = ref(null)
const pieChartRef = ref(null)
const barChartRef = ref(null)
const userTrendChartRef = ref(null)

const trendChart = ref(null)
const pieChart = ref(null)
const barChart = ref(null)
const userTrendChart = ref(null)

const todayStats = computed(() => {
  const stats = dashboardData.value.statistics || {}
  return [
    { name: '今日新增用户', value: stats.today_users || 0, type: 'text-primary' },
    { name: '今日分析次数', value: stats.today_analyses || 0, type: 'text-primary' },
    { name: '总用户数', value: stats.total_users || 0, type: '' },
    { name: '活跃用户数', value: stats.active_users || 0, type: 'text-success' },
    { name: '总分析次数', value: stats.total_analyses || 0, type: '' },
    { name: '积极情感占比', value: (stats.positive_rate || 0) + '%', type: 'text-success' }
  ]
})

const initTrendChart = () => {
  if (!trendChartRef.value) return
  
  trendChart.value = echarts.init(trendChartRef.value)
  
  const dates = trendData.value.map(item => item.date)
  const positiveData = trendData.value.map(item => item.positive)
  const negativeData = trendData.value.map(item => item.negative)
  const neutralData = trendData.value.map(item => item.neutral)
  
  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['积极', '消极', '中性'],
      top: '0%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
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
  
  trendChart.value.setOption(option)
}

const initPieChart = () => {
  if (!pieChartRef.value) return
  
  pieChart.value = echarts.init(pieChartRef.value)
  
  const stats = dashboardData.value.statistics || {}
  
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

const initBarChart = () => {
  if (!barChartRef.value) return
  
  barChart.value = echarts.init(barChartRef.value)
  
  const stats = dashboardData.value.statistics || {}
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    legend: {
      data: ['积极', '消极', '中性'],
      top: '0%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['情感分布']
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '积极',
        type: 'bar',
        stack: 'total',
        data: [stats.positive_analyses || 0],
        itemStyle: { 
          color: '#67c23a',
          borderRadius: [8, 8, 0, 0]
        }
      },
      {
        name: '消极',
        type: 'bar',
        stack: 'total',
        data: [stats.negative_analyses || 0],
        itemStyle: { 
          color: '#f56c6c'
        }
      },
      {
        name: '中性',
        type: 'bar',
        stack: 'total',
        data: [stats.neutral_analyses || 0],
        itemStyle: { 
          color: '#909399',
          borderRadius: [8, 8, 0, 0]
        }
      }
    ]
  }
  
  barChart.value.setOption(option)
}

const initUserTrendChart = () => {
  if (!userTrendChartRef.value) return
  
  userTrendChart.value = echarts.init(userTrendChartRef.value)
  
  const dates = []
  const userData = []
  const now = new Date()
  
  for (let i = 29; i >= 0; i--) {
    const date = new Date(now)
    date.setDate(date.getDate() - i)
    dates.push(date.toISOString().split('T')[0])
    userData.push(Math.floor(Math.random() * 10))
  }
  
  const option = {
    tooltip: {
      trigger: 'axis'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: {
        rotate: 45,
        interval: 4
      }
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        type: 'line',
        smooth: true,
        data: userData,
        itemStyle: { color: '#409eff' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
          ])
        }
      }
    ]
  }
  
  userTrendChart.value.setOption(option)
}

const fetchTrendData = async () => {
  try {
    const response = await getGlobalTrend(trendDays.value)
    trendData.value = response.trend || []
    initTrendChart()
  } catch (error) {
    console.error('Fetch trend error:', error)
  }
}

const fetchAllData = async () => {
  try {
    const response = await getDashboard()
    dashboardData.value = response
    
    const positiveRate = response.statistics?.total_analyses > 0 
      ? (response.statistics.positive_analyses / response.statistics.total_analyses * 100).toFixed(2)
      : 0
    dashboardData.value.statistics.positive_rate = positiveRate
    
    initPieChart()
    initBarChart()
    initUserTrendChart()
  } catch (error) {
    console.error('Fetch dashboard error:', error)
  }
}

onMounted(() => {
  fetchTrendData()
  fetchAllData()
  
  const handleResize = () => {
    trendChart.value?.resize()
    pieChart.value?.resize()
    barChart.value?.resize()
    userTrendChart.value?.resize()
  }
  
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  trendChart.value?.dispose()
  pieChart.value?.dispose()
  barChart.value?.dispose()
  userTrendChart.value?.dispose()
})
</script>

<style scoped>
.global-statistics-container {
  padding: 0;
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
  height: 350px;
}

.chart-container-large {
  width: 100%;
  height: 400px;
}

.text-primary {
  color: #409eff;
  font-weight: bold;
}

.text-success {
  color: #67c23a;
  font-weight: bold;
}
</style>
