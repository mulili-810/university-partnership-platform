import request from './request'

export const listResourceTypes = () => request.get('/resources/types')
export const listResources = (params) => request.get('/resources', { params })
export const listMyResources = (params) => request.get('/resources/mine', { params })
export const getResource = (id) => request.get(`/resources/${id}`)
export const createResource = (data) => request.post('/resources', data)
export const updateResource = (id, data) => request.put(`/resources/${id}`, data)
export const deleteResource = (id) => request.delete(`/resources/${id}`)
