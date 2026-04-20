import request from '@/utils/request'

export function getDashboard() {
  return request({
    url: '/admin/dashboard',
    method: 'get'
  })
}

export function getUsers(params) {
  return request({
    url: '/admin/users',
    method: 'get',
    params
  })
}

export function getUserDetail(userId) {
  return request({
    url: `/admin/users/${userId}`,
    method: 'get'
  })
}

export function toggleUserStatus(userId) {
  return request({
    url: `/admin/users/${userId}/toggle-status`,
    method: 'post'
  })
}

export function changeUserRole(userId, role) {
  return request({
    url: `/admin/users/${userId}/change-role`,
    method: 'post',
    data: { role }
  })
}

export function resetUserPassword(userId) {
  return request({
    url: `/admin/users/${userId}/reset-password`,
    method: 'post'
  })
}

export function getAllAnalyses(params) {
  return request({
    url: '/admin/analyses',
    method: 'get',
    params
  })
}

export function getLogs(params) {
  return request({
    url: '/admin/logs',
    method: 'get',
    params
  })
}

export function getGlobalTrend(days) {
  return request({
    url: '/admin/statistics/trend',
    method: 'get',
    params: { days }
  })
}

export function cleanData(data) {
  return request({
    url: '/admin/clean-data',
    method: 'post',
    data
  })
}
