import request from './request'

export const listApplications = (params) => request.get('/applications', { params })
export const getApplication = (id) => request.get(`/applications/${id}`)
export const createApplication = (data) => request.post('/applications', data)
export const processApplication = (id, data) => request.post(`/applications/${id}/process`, data)
export const listMessages = (id, params) => request.get(`/applications/${id}/messages`, {params})
export const sendMessage = (id, data) => request.post(`/applications/${id}/messages`, data)
