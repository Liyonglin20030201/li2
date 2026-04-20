import request from '@/utils/request'

export function singleAnalysis(data) {
  return request({
    url: '/analysis/single',
    method: 'post',
    data
  })
}

export function batchUpload(file, onUploadProgress) {
  const formData = new FormData()
  formData.append('file', file)
  
  return request({
    url: '/analysis/batch/upload',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    onUploadProgress
  })
}

export function getBatchResult(batchId) {
  return request({
    url: `/analysis/batch/${batchId}`,
    method: 'get'
  })
}

export function downloadBatchResult(batchId) {
  return request({
    url: `/analysis/batch/${batchId}/download`,
    method: 'get',
    responseType: 'blob'
  })
}

export function getStatistics() {
  return request({
    url: '/analysis/statistics',
    method: 'get'
  })
}
