import request from '@/utils/request'

export function login(data) {
  return request({
    url: '/auth/login',
    method: 'post',
    data
  })
}

export function register(data) {
  return request({
    url: '/auth/register',
    method: 'post',
    data
  })
}

export function logout() {
  return request({
    url: '/auth/logout',
    method: 'post'
  })
}

export function getUserInfo() {
  return request({
    url: '/auth/profile',
    method: 'get'
  })
}

export function updateUserInfo(data) {
  return request({
    url: '/auth/profile',
    method: 'put',
    data
  })
}

export function checkAdmin() {
  return request({
    url: '/auth/check-admin',
    method: 'get'
  })
}
