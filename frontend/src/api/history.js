import request from '@/utils/request'

export function getRecords(params) {
  return request({
    url: '/history/records',
    method: 'get',
    params
  })
}

export function getRecordDetail(recordId) {
  return request({
    url: `/history/records/${recordId}`,
    method: 'get'
  })
}

export function deleteRecord(recordId) {
  return request({
    url: `/history/records/${recordId}`,
    method: 'delete'
  })
}

export function clearRecords() {
  return request({
    url: '/history/records',
    method: 'delete'
  })
}

export function getBatches(params) {
  return request({
    url: '/history/batches',
    method: 'get',
    params
  })
}

export function getTrend(days) {
  return request({
    url: '/history/trend',
    method: 'get',
    params: { days }
  })
}

export function getWordFrequency() {
  return request({
    url: '/history/word-frequency',
    method: 'get'
  })
}
