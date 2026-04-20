<template>
  <div class="history-container">
    <el-card class="filter-card">
      <el-form :inline="true" :model="filterForm" class="filter-form">
        <el-form-item label="情感倾向">
          <el-select v-model="filterForm.sentiment" placeholder="全部" clearable style="width: 120px;">
            <el-option label="积极" value="positive" />
            <el-option label="消极" value="negative" />
            <el-option label="中性" value="neutral" />
          </el-select>
        </el-form-item>
        <el-form-item label="分析类型">
          <el-select v-model="filterForm.analysis_type" placeholder="全部" clearable style="width: 120px;">
            <el-option label="单文本" value="single" />
            <el-option label="批量" value="batch" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="filterForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchRecords">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetFilter">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="records-card">
          <template #header>
            <div class="card-header">
              <span>分析记录</span>
              <el-button type="danger" text @click="handleClearAll">
                <el-icon><Delete /></el-icon>
                清空所有记录
              </el-button>
            </div>
          </template>
          <el-table :data="records" stripe v-loading="loading">
            <el-table-column prop="text" label="文本内容" min-width="300">
              <template #default="{ row }">
                <el-tooltip :content="row.full_text" placement="top" :disabled="row.text.length < 50">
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
                <span>{{ row.confidence }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="analysis_type" label="分析类型" width="100">
              <template #default="{ row }">
                <el-tag :type="row.analysis_type === 'single' ? 'primary' : 'success'" size="small">
                  {{ row.analysis_type === 'single' ? '单文本' : '批量' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="分析时间" width="180" />
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" text size="small" @click="viewDetail(row)">
                  详情
                </el-button>
                <el-button type="danger" text size="small" @click="handleDelete(row)">
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            :total="total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="fetchRecords"
            @current-change="fetchRecords"
            class="pagination"
          />
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="detailVisible" title="分析详情" width="600px">
      <el-descriptions :column="2" border v-if="currentRecord">
        <el-descriptions-item label="文本内容" :span="2">
          {{ currentRecord.full_text }}
        </el-descriptions-item>
        <el-descriptions-item label="情感倾向">
          <el-tag :type="getSentimentType(currentRecord.sentiment)">
            {{ currentRecord.sentiment_cn }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="置信度">
          {{ currentRecord.confidence }}%
        </el-descriptions-item>
        <el-descriptions-item label="分析类型">
          {{ currentRecord.analysis_type === 'single' ? '单文本分析' : '批量分析' }}
        </el-descriptions-item>
        <el-descriptions-item label="分析时间">
          {{ currentRecord.created_at }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getRecords, deleteRecord, clearRecords } from '@/api/history'
import { ElMessage, ElMessageBox } from 'element-plus'

const records = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const detailVisible = ref(false)
const currentRecord = ref(null)

const filterForm = reactive({
  sentiment: '',
  analysis_type: '',
  dateRange: []
})

const getSentimentType = (sentiment) => {
  const types = {
    positive: 'success',
    negative: 'danger',
    neutral: 'info'
  }
  return types[sentiment] || 'info'
}

const fetchRecords = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value
    }
    
    if (filterForm.sentiment) {
      params.sentiment = filterForm.sentiment
    }
    
    if (filterForm.analysis_type) {
      params.analysis_type = filterForm.analysis_type
    }
    
    if (filterForm.dateRange && filterForm.dateRange.length === 2) {
      params.start_date = filterForm.dateRange[0]
      params.end_date = filterForm.dateRange[1]
    }
    
    const response = await getRecords(params)
    records.value = response.records
    total.value = response.pagination.total
  } catch (error) {
    console.error('Fetch records error:', error)
  } finally {
    loading.value = false
  }
}

const searchRecords = () => {
  currentPage.value = 1
  fetchRecords()
}

const resetFilter = () => {
  filterForm.sentiment = ''
  filterForm.analysis_type = ''
  filterForm.dateRange = []
  currentPage.value = 1
  fetchRecords()
}

const viewDetail = (row) => {
  currentRecord.value = row
  detailVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除这条记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await deleteRecord(row.id)
    ElMessage.success('删除成功')
    fetchRecords()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete error:', error)
    }
  }
}

const handleClearAll = async () => {
  try {
    await ElMessageBox.confirm('确定要清空所有分析记录吗？此操作不可恢复！', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await clearRecords()
    ElMessage.success('清空成功')
    fetchRecords()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Clear error:', error)
    }
  }
}

onMounted(() => {
  fetchRecords()
})
</script>

<style scoped>
.history-container {
  padding: 0;
}

.filter-card {
  border-radius: 8px;
  margin-bottom: 20px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.records-card {
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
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
