<template>
  <div class="visualization-container">
    <el-row :gutter="20">
      <el-col :span="16">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>情感趋势图</span>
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
      <el-col :span="8">
        <el-card class="chart-card">
          <template #header>
            <span>情感占比饼图</span>
          </template>
          <div ref="pieChartRef" class="chart-container-large"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>正面关键词词云</span>
          </template>
          <div ref="positiveWordCloudRef" class="chart-container-large"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>负面关键词词云</span>
          </template>
          <div ref="negativeWordCloudRef" class="chart-container-large"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card class="chart-card">
          <template #header>
            <span>情感分布柱状图</span>
          </template>
          <div ref="barChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { getStatistics } from '@/api/analysis'
import { getTrend, getWordFrequency } from '@/api/history'
import * as echarts from 'echarts'
import 'echarts-wordcloud'

const trendDays = ref(7)
const statistics = ref({
  total: 0,
  positive: 0,
  negative: 0,
  neutral: 0
})
const trendData = ref([])
const wordFrequency = ref({
  positive_words: [],
  negative_words: []
})

const trendChartRef = ref(null)
const pieChartRef = ref(null)
const positiveWordCloudRef = ref(null)
const negativeWordCloudRef = ref(null)
const barChartRef = ref(null)

const trendChart = ref(null)
const pieChart = ref(null)
const positiveWordCloudChart = ref(null)
const negativeWordCloudChart = ref(null)
const barChart = ref(null)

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
      top: '15%',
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
            { offset: 0, color: 'rgba(103, 194, 58, 0.4)' },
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
            { offset: 0, color: 'rgba(245, 108, 108, 0.4)' },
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
            { offset: 0, color: 'rgba(144, 147, 153, 0.4)' },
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
        name: '情感占比',
        type: 'pie',
        radius: ['45%', '70%'],
        center: ['60%', '50%'],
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
            fontSize: 18,
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: false
        },
        data: [
          { value: statistics.value.positive, name: '积极', itemStyle: { color: '#67c23a' } },
          { value: statistics.value.negative, name: '消极', itemStyle: { color: '#f56c6c' } },
          { value: statistics.value.neutral, name: '中性', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }
  
  pieChart.value.setOption(option)
}

const initWordCloud = (container, data, title, color) => {
  if (!container) return
  
  const chart = echarts.init(container)
  
  const wordData = data.map(item => ({
    name: item.word,
    value: item.count * 10
  }))
  
  const option = {
    tooltip: {
      show: true
    },
    series: [{
      type: 'wordCloud',
      gridSize: 8,
      sizeRange: [12, 50],
      rotationRange: [-45, 45],
      shape: 'circle',
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 'bold',
        color: function () {
          return color
        }
      },
      emphasis: {
        textStyle: {
          shadowBlur: 10,
          shadowColor: color
        }
      },
      data: wordData.length > 0 ? wordData : [
        { name: '暂无数据', value: 50 }
      ]
    }]
  }
  
  chart.setOption(option)
  return chart
}

const initBarChart = () => {
  if (!barChartRef.value) return
  
  barChart.value = echarts.init(barChartRef.value)
  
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
        data: [statistics.value.positive],
        itemStyle: { 
          color: '#67c23a',
          borderRadius: [8, 8, 0, 0]
        }
      },
      {
        name: '消极',
        type: 'bar',
        stack: 'total',
        data: [statistics.value.negative],
        itemStyle: { 
          color: '#f56c6c'
        }
      },
      {
        name: '中性',
        type: 'bar',
        stack: 'total',
        data: [statistics.value.neutral],
        itemStyle: { 
          color: '#909399',
          borderRadius: [8, 8, 0, 0]
        }
      }
    ]
  }
  
  barChart.value.setOption(option)
}

const fetchTrendData = async () => {
  try {
    const response = await getTrend(trendDays.value)
    trendData.value = response.trend || []
    initTrendChart()
  } catch (error) {
    console.error('Fetch trend error:', error)
  }
}

const fetchAllData = async () => {
  try {
    const [statsRes, wordRes] = await Promise.all([
      getStatistics(),
      getWordFrequency()
    ])
    
    statistics.value = {
      total: statsRes.total,
      positive: statsRes.positive,
      negative: statsRes.negative,
      neutral: statsRes.neutral
    }
    
    wordFrequency.value = {
      positive_words: wordRes.positive_words || [],
      negative_words: wordRes.negative_words || []
    }
    
    initPieChart()
    initBarChart()
    
    positiveWordCloudChart.value = initWordCloud(
      positiveWordCloudRef.value,
      wordFrequency.value.positive_words,
      '正面关键词',
      '#67c23a'
    )
    
    negativeWordCloudChart.value = initWordCloud(
      negativeWordCloudRef.value,
      wordFrequency.value.negative_words,
      '负面关键词',
      '#f56c6c'
    )
  } catch (error) {
    console.error('Fetch data error:', error)
  }
}

onMounted(() => {
  fetchTrendData()
  fetchAllData()
  
  const handleResize = () => {
    trendChart.value?.resize()
    pieChart.value?.resize()
    positiveWordCloudChart.value?.resize()
    negativeWordCloudChart.value?.resize()
    barChart.value?.resize()
  }
  
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  trendChart.value?.dispose()
  pieChart.value?.dispose()
  positiveWordCloudChart.value?.dispose()
  negativeWordCloudChart.value?.dispose()
  barChart.value?.dispose()
})
</script>

<style scoped>
.visualization-container {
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
</style>
