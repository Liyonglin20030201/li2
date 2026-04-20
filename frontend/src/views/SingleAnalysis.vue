<template>
  <div class="single-analysis-container">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="input-card">
          <template #header>
            <div class="card-header">
              <span>文本输入</span>
              <span class="text-count">{{ textLength }}/5000</span>
            </div>
          </template>
          <el-input
            v-model="inputText"
            type="textarea"
            :rows="8"
            placeholder="请输入要分析的文本内容..."
            maxlength="5000"
            show-word-limit
          />
          <div class="input-actions">
            <el-button @click="clearInput">
              <el-icon><Delete /></el-icon>
              清空
            </el-button>
            <el-button type="primary" :loading="analyzing" @click="analyzeText">
              <el-icon><Search /></el-icon>
              开始分析
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" v-if="analysisResult">
      <el-col :span="24">
        <el-card class="result-card">
          <template #header>
            <div class="card-header">
              <span>分析结果</span>
            </div>
          </template>
          <el-row :gutter="30">
            <el-col :span="8">
              <div class="result-main">
                <div class="result-sentiment" :class="analysisResult.sentiment">
                  <el-icon size="60">
                    <CircleCheck v-if="analysisResult.sentiment === 'positive'" />
                    <CircleClose v-else-if="analysisResult.sentiment === 'negative'" />
                    <InfoFilled v-else />
                  </el-icon>
                  <div class="sentiment-text">{{ analysisResult.sentiment_cn }}</div>
                </div>
                <div class="result-confidence">
                  <span class="confidence-label">置信度</span>
                  <span class="confidence-value">{{ analysisResult.confidence }}%</span>
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="result-details">
                <div class="detail-item">
                  <span class="detail-label">文本长度</span>
                  <span class="detail-value">{{ analysisResult.text_length }} 字</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">情感分值</span>
                  <span class="detail-value">{{ analysisResult.sentiment_score.toFixed(4) }}</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">分析时间</span>
                  <span class="detail-value">{{ new Date().toLocaleString() }}</span>
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div ref="gaugeChartRef" class="gauge-chart"></div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" v-if="analysisResult">
      <el-col :span="12">
        <el-card class="keywords-card">
          <template #header>
            <span>正面关键词</span>
          </template>
          <div class="keywords-container" v-if="analysisResult.positive_words.length > 0">
            <el-tag
              v-for="(word, index) in analysisResult.positive_words"
              :key="index"
              type="success"
              size="large"
              effect="light"
              class="keyword-tag"
            >
              {{ word }}
            </el-tag>
          </div>
          <el-empty v-else description="未检测到正面关键词" :image-size="60" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="keywords-card">
          <template #header>
            <span>负面关键词</span>
          </template>
          <div class="keywords-container" v-if="analysisResult.negative_words.length > 0">
            <el-tag
              v-for="(word, index) in analysisResult.negative_words"
              :key="index"
              type="danger"
              size="large"
              effect="light"
              class="keyword-tag"
            >
              {{ word }}
            </el-tag>
          </div>
          <el-empty v-else description="未检测到负面关键词" :image-size="60" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="history-card">
          <template #header>
            <div class="card-header">
              <span>历史分析记录</span>
              <el-button type="primary" text @click="fetchHistory">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </template>
          <el-table :data="historyRecords" stripe v-loading="historyLoading">
            <el-table-column prop="text" label="文本内容" min-width="300">
              <template #default="{ row }">
                <span class="text-truncate-2">{{ row.text }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="sentiment_cn" label="情感倾向" width="100">
              <template #default="{ row }">
                <el-tag :type="getSentimentType(row.sentiment)" size="small">
                  {{ row.sentiment_cn }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="confidence" label="置信度" width="100">
              <template #default="{ row }">
                <span>{{ row.confidence }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="分析时间" width="180" />
          </el-table>
          <el-pagination
            v-model:current-page="historyPage"
            v-model:page-size="historyPageSize"
            :page-sizes="[5, 10, 20]"
            :total="historyTotal"
            layout="total, sizes, prev, pager, next"
            @size-change="fetchHistory"
            @current-change="fetchHistory"
            class="pagination"
          />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { singleAnalysis } from '@/api/analysis'
import { getRecords } from '@/api/history'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const inputText = ref('')
const analyzing = ref(false)
const analysisResult = ref(null)
const gaugeChartRef = ref(null)
const gaugeChart = ref(null)

const historyRecords = ref([])
const historyLoading = ref(false)
const historyPage = ref(1)
const historyPageSize = ref(5)
const historyTotal = ref(0)

const textLength = computed(() => inputText.value.length)

const getSentimentType = (sentiment) => {
  const types = {
    positive: 'success',
    negative: 'danger',
    neutral: 'info'
  }
  return types[sentiment] || 'info'
}

const initGaugeChart = (score) => {
  if (!gaugeChartRef.value) return
  
  gaugeChart.value = echarts.init(gaugeChartRef.value)
  
  const option = {
    series: [
      {
        type: 'gauge',
        startAngle: 180,
        endAngle: 0,
        min: 0,
        max: 1,
        splitNumber: 10,
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 1,
            y2: 0,
            colorStops: [
              { offset: 0, color: '#f56c6c' },
              { offset: 0.5, color: '#909399' },
              { offset: 1, color: '#67c23a' }
            ]
          }
        },
        progress: {
          show: true,
          width: 18
        },
        pointer: {
          show: false
        },
        axisLine: {
          lineStyle: {
            width: 18,
            color: [
              [0.4, '#f56c6c'],
              [0.6, '#909399'],
              [1, '#67c23a']
            ]
          }
        },
        axisTick: {
          show: false
        },
        splitLine: {
          show: false
        },
        axisLabel: {
          show: false
        },
        title: {
          show: false
        },
        detail: {
          valueAnimation: true,
          lineHeight: 40,
          fontSize: 24,
          offsetCenter: [0, '-15%'],
          formatter: function (value) {
            return (value * 100).toFixed(1) + '%'
          },
          color: '#303133'
        },
        data: [
          {
            value: score
          }
        ]
      }
    ]
  }
  
  gaugeChart.value.setOption(option)
}

const clearInput = () => {
  inputText.value = ''
  analysisResult.value = null
}

const analyzeText = async () => {
  if (!inputText.value.trim()) {
    ElMessage.warning('请输入要分析的文本')
    return
  }
  
  analyzing.value = true
  try {
    const response = await singleAnalysis({ text: inputText.value })
    analysisResult.value = response.result
    ElMessage.success('分析完成')
    
    initGaugeChart(response.result.sentiment_score)
    fetchHistory()
  } catch (error) {
    console.error('Analysis error:', error)
  } finally {
    analyzing.value = false
  }
}

const fetchHistory = async () => {
  historyLoading.value = true
  try {
    const response = await getRecords({
      page: historyPage.value,
      per_page: historyPageSize.value,
      analysis_type: 'single'
    })
    historyRecords.value = response.records
    historyTotal.value = response.pagination.total
  } catch (error) {
    console.error('Fetch history error:', error)
  } finally {
    historyLoading.value = false
  }
}

onMounted(() => {
  fetchHistory()
})

onUnmounted(() => {
  gaugeChart.value?.dispose()
})
</script>

<style scoped>
.single-analysis-container {
  padding: 0;
}

.input-card,
.result-card,
.keywords-card,
.history-card {
  border-radius: 8px;
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.text-count {
  color: #909399;
  font-size: 14px;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 20px;
}

.result-main {
  text-align: center;
}

.result-sentiment {
  padding: 30px 0;
}

.result-sentiment.positive {
  color: #67c23a;
}

.result-sentiment.negative {
  color: #f56c6c;
}

.result-sentiment.neutral {
  color: #909399;
}

.sentiment-text {
  font-size: 28px;
  font-weight: bold;
  margin-top: 15px;
}

.result-confidence {
  margin-top: 20px;
}

.confidence-label {
  color: #909399;
  font-size: 14px;
}

.confidence-value {
  display: block;
  font-size: 32px;
  font-weight: bold;
  color: #303133;
  margin-top: 5px;
}

.result-details {
  padding: 20px 0;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #ebeef5;
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-label {
  color: #909399;
}

.detail-value {
  font-weight: 500;
  color: #303133;
}

.gauge-chart {
  width: 100%;
  height: 200px;
}

.keywords-container {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  min-height: 80px;
}

.keyword-tag {
  margin: 0;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.text-truncate-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
