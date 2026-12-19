import request from './request'

export const listUsers = (params) => request.get('/admin/users', { params })
export const auditUser = (id, data) => request.post(`/admin/users/${id}/audit`, data)
export const updateUser = (id, data) => request.put(`/admin/users/${id}`, data)
export const resetUserPassword = (id, data) => request.post(`/admin/users/${id}/password`, data)

// 统计
export const getStats = () => request.get('/admin/stats')

// 单位全量管理
export const listAllOrganizations = (params) => request.get('/admin/organizations', { params })
export const toggleOrganization = (id, status) => request.post(`/admin/organizations/${id}/status`, { status })

// 资源全量管理
export const listAllResources = (params) => request.get('/admin/resources', { params })
export const setResourceStatus = (id, status) => request.post(`/admin/resources/${id}/status`, { status })

// 成果全量管理
export const listAllAchievements = (params) => request.get('/admin/achievements', { params })
export const setAchievementStatus = (id, status) => request.post(`/admin/achievements/${id}/status`, { status })

// 操作日志
export const listLogs = (params) => request.get('/admin/logs', { params })
