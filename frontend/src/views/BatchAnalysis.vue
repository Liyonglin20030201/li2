<template>
  <div class="batch-analysis-container">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="upload-card">
          <template #header>
            <div class="card-header">
              <span>上传文件</span>
              <span class="format-hint">支持格式：TXT、CSV、Excel</span>
            </div>
          </template>
          <el-upload
            ref="uploadRef"
            class="upload-area"
            drag
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            :on-exceed="handleExceed"
            accept=".txt,.csv,.xlsx,.xls"
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                仅支持 txt、csv、xlsx、xls 格式文件，文件大小不超过 16MB
              </div>
            </template>
          </el-upload>
          <div class="upload-actions" v-if="selectedFile">
            <el-alert
              :title="`已选择文件：${selectedFile.name}`"
              type="success"
              :closable="false"
              show-icon
            />
            <div class="action-buttons">
              <el-button @click="clearFile">
                <el-icon><Delete /></el-icon>
                取消选择
              </el-button>
              <el-button type="primary" :loading="uploading" @click="startBatchAnalysis">
                <el-icon><Upload /></el-icon>
                开始分析
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" v-if="batchResult">
      <el-col :span="24">
        <el-card class="result-card">
          <template #header>
            <div class="card-header">
              <span>分析结果 - {{ batchResult.batch.filename }}</span>
              <el-button type="primary" @click="downloadResult">
                <el-icon><Download /></el-icon>
                下载报表
              </el-button>
            </div>
          </template>
          <el-row :gutter="20">
            <el-col :span="6">
              <el-card class="stat-item" shadow="hover">
                <div class="stat-content">
                  <el-icon size="28" class="stat-icon"><Document /></el-icon>
                  <div class="stat-info">
                    <div class="stat-value">{{ batchResult.summary.total }}</div>
                    <div class="stat-label">总条数</div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-item success" shadow="hover">
                <div class="stat-content">
                  <el-icon size="28" class="stat-icon"><CircleCheck /></el-icon>
                  <div class="stat-info">
                    <div class="stat-value">{{ batchResult.summary.positive }}</div>
                    <div class="stat-label">积极情感</div>
                    <div class="stat-rate">{{ batchResult.summary.positive_rate }}%</div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-item danger" shadow="hover">
                <div class="stat-content">
                  <el-icon size="28" class="stat-icon"><CircleClose /></el-icon>
                  <div class="stat-info">
                    <div class="stat-value">{{ batchResult.summary.negative }}</div>
                    <div class="stat-label">消极情感</div>
                    <div class="stat-rate">{{ batchResult.summary.negative_rate }}%</div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-item info" shadow="hover">
                <div class="stat-content">
                  <el-icon size="28" class="stat-icon"><InfoFilled /></el-icon>
                  <div class="stat-info">
                    <div class="stat-value">{{ batchResult.summary.neutral }}</div>
                    <div class="stat-label">中性情感</div>
                    <div class="stat-rate">{{ batchResult.summary.neutral_rate }}%</div>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>

          <el-row :gutter="20" style="margin-top: 20px;">
            <el-col :span="12">
              <el-card class="chart-card">
                <template #header>
                  <span>情感分布饼图</span>
                </template>
                <div ref="pieChartRef" class="chart-container"></div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card class="chart-card">
                <template #header>
                  <span>情感分布柱状图</span>
                </template>
                <div ref="barChartRef" class="chart-container"></div>
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" v-if="batchResult">
      <el-col :span="24">
        <el-card class="details-card">
          <template #header>
            <div class="card-header">
              <span>详细结果列表</span>
            </div>
          </template>
          <el-table :data="batchResult.results" stripe max-height="400">
            <el-table-column type="index" label="序号" width="80" />
            <el-table-column prop="text" label="文本内容" min-width="300">
              <template #default="{ row }">
                <el-tooltip :content="row.text" placement="top" :disabled="row.text.length < 50">
                  <span class="text-truncate-2">{{ row.text }}</span>
                </el-tooltip>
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
                <el-progress :percentage="row.confidence" :status="getProgressStatus(row.sentiment)" :stroke-width="10" />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="history-card">
          <template #header>
            <div class="card-header">
              <span>历史批量分析</span>
              <el-button type="primary" text @click="fetchBatchHistory">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </template>
          <el-table :data="batchHistory" stripe v-loading="historyLoading">
            <el-table-column prop="filename" label="文件名" min-width="200" />
            <el-table-column prop="file_type" label="文件类型" width="100">
              <template #default="{ row }">
                <el-tag size="small">{{ row.file_type.toUpperCase() }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="total_count" label="总条数" width="100" />
            <el-table-column label="情感分布" min-width="250">
              <template #default="{ row }">
                <div class="distribution-inline">
                  <el-tag type="success" size="small" effect="light">积极: {{ row.positive_count }}</el-tag>
                  <el-tag type="danger" size="small" effect="light">消极: {{ row.negative_count }}</el-tag>
                  <el-tag type="info" size="small" effect="light">中性: {{ row.neutral_count }}</el-tag>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="分析时间" width="180" />
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" text size="small" @click="viewBatchDetail(row.batch_id)">
                  查看
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-pagination
            v-model:current-page="historyPage"
            v-model:page-size="historyPageSize"
            :page-sizes="[5, 10, 20]"
            :total="historyTotal"
            layout="total, sizes, prev, pager, next"
            @size-change="fetchBatchHistory"
            @current-change="fetchBatchHistory"
            class="pagination"
          />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { batchUpload, getBatchResult, downloadBatchResult } from '@/api/analysis'
import { getBatches } from '@/api/history'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'

const uploadRef = ref(null)
const selectedFile = ref(null)
const uploading = ref(false)
const batchResult = ref(null)

const pieChartRef = ref(null)
const barChartRef = ref(null)
const pieChart = ref(null)
const barChart = ref(null)

const batchHistory = ref([])
const historyLoading = ref(false)
const historyPage = ref(1)
const historyPageSize = ref(5)
const historyTotal = ref(0)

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

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const handleExceed = () => {
  ElMessage.warning('只能上传一个文件')
}

const clearFile = () => {
  selectedFile.value = null
  uploadRef.value?.clearFiles()
}

const initCharts = (summary) => {
  if (!pieChartRef.value || !barChartRef.value) return
  
  pieChart.value = echarts.init(pieChartRef.value)
  barChart.value = echarts.init(barChartRef.value)
  
  const pieOption = {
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
        data: [
          { value: summary.positive, name: '积极', itemStyle: { color: '#67c23a' } },
          { value: summary.negative, name: '消极', itemStyle: { color: '#f56c6c' } },
          { value: summary.neutral, name: '中性', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }
  
  const barOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['积极', '消极', '中性']
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        type: 'bar',
        data: [
          { value: summary.positive, itemStyle: { color: '#67c23a' } },
          { value: summary.negative, itemStyle: { color: '#f56c6c' } },
          { value: summary.neutral, itemStyle: { color: '#909399' } }
        ],
        itemStyle: {
          borderRadius: [8, 8, 0, 0]
        }
      }
    ]
  }
  
  pieChart.value.setOption(pieOption)
  barChart.value.setOption(barOption)
}

const startBatchAnalysis = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  
  uploading.value = true
  try {
    const response = await batchUpload(selectedFile.value)
    ElMessage.success('分析完成')
    
    const detailResponse = await getBatchResult(response.batch_id)
    batchResult.value = detailResponse
    
    initCharts(detailResponse.summary)
    fetchBatchHistory()
  } catch (error) {
    console.error('Batch analysis error:', error)
  } finally {
    uploading.value = false
  }
}

const viewBatchDetail = async (batchId) => {
  try {
    const response = await getBatchResult(batchId)
    batchResult.value = response
    initCharts(response.summary)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  } catch (error) {
    console.error('Fetch batch detail error:', error)
  }
}

const downloadResult = async () => {
  if (!batchResult.value) return
  
  try {
    const response = await downloadBatchResult(batchResult.value.batch.batch_id)
    
    const blob = new Blob([response], {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    })
    
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `情感分析结果_${batchResult.value.batch.filename}`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
    ElMessage.success('下载成功')
  } catch (error) {
    console.error('Download error:', error)
  }
}

const fetchBatchHistory = async () => {
  historyLoading.value = true
  try {
    const response = await getBatches({
      page: historyPage.value,
      per_page: historyPageSize.value
    })
    batchHistory.value = response.batches
    historyTotal.value = response.pagination.total
  } catch (error) {
    console.error('Fetch batch history error:', error)
  } finally {
    historyLoading.value = false
  }
}

onMounted(() => {
  fetchBatchHistory()
})

onUnmounted(() => {
  pieChart.value?.dispose()
  barChart.value?.dispose()
})
</script>

<style scoped>
.batch-analysis-container {
  padding: 0;
}

.upload-card,
.result-card,
.details-card,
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

.format-hint {
  color: #909399;
  font-size: 13px;
}

.upload-area {
  width: 100%;
}

.upload-actions {
  margin-top: 20px;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 15px;
}

.stat-item {
  border-radius: 8px;
}

.stat-item.success {
  background: linear-gradient(135deg, #f0f9eb 0%, #e1f3d8 100%);
}

.stat-item.danger {
  background: linear-gradient(135deg, #fef0f0 0%, #fde2e2 100%);
}

.stat-item.info {
  background: linear-gradient(135deg, #f4f4f5 0%, #e9e9eb 100%);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  color: #409eff;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.stat-rate {
  font-size: 12px;
  color: #606266;
  margin-top: 3px;
}

.chart-card {
  border-radius: 8px;
}

.chart-container {
  width: 100%;
  height: 300px;
}

.distribution-inline {
  display: flex;
  gap: 8px;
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
