<template>
  <div class="analysis-management-container">
    <el-card class="filter-card">
      <el-form :inline="true" :model="filterForm" class="filter-form">
        <el-form-item label="情感倾向">
          <el-select v-model="filterForm.sentiment" placeholder="全部" clearable style="width: 120px;">
            <el-option label="积极" value="positive" />
            <el-option label="消极" value="negative" />
            <el-option label="中性" value="neutral" />
          </el-select>
        </el-form-item>
        <el-form-item label="用户ID">
          <el-input v-model="filterForm.user_id" placeholder="用户ID" clearable style="width: 120px;" />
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
          <el-button type="primary" @click="searchAnalyses">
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

    <el-card class="table-card">
      <el-table :data="analyses" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="user_id" label="用户ID" width="100" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="text" label="文本内容" min-width="250">
          <template #default="{ row }">
            <el-tooltip :content="row.text" placement="top" :disabled="row.text.length < 50">
              <span class="text-truncate">{{ row.text }}</span>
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
      </el-table>
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchAnalyses"
        @current-change="fetchAnalyses"
        class="pagination"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getAllAnalyses } from '@/api/admin'

const analyses = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const filterForm = reactive({
  sentiment: '',
  user_id: '',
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

const fetchAnalyses = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value
    }
    
    if (filterForm.sentiment) {
      params.sentiment = filterForm.sentiment
    }
    
    if (filterForm.user_id) {
      params.user_id = filterForm.user_id
    }
    
    if (filterForm.dateRange && filterForm.dateRange.length === 2) {
      params.start_date = filterForm.dateRange[0]
      params.end_date = filterForm.dateRange[1]
    }
    
    const response = await getAllAnalyses(params)
    analyses.value = response.records
    total.value = response.pagination.total
  } catch (error) {
    console.error('Fetch analyses error:', error)
  } finally {
    loading.value = false
  }
}

const searchAnalyses = () => {
  currentPage.value = 1
  fetchAnalyses()
}

const resetFilter = () => {
  filterForm.sentiment = ''
  filterForm.user_id = ''
  filterForm.dateRange = []
  currentPage.value = 1
  fetchAnalyses()
}

onMounted(() => {
  fetchAnalyses()
})
</script>

<style scoped>
.analysis-management-container {
  padding: 0;
}

.filter-card,
.table-card {
  border-radius: 8px;
  margin-bottom: 20px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.text-truncate {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  display: block;
}
</style>
