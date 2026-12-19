import request from './request'

export const listOrganizations = (params) => request.get('/organizations', { params })
export const getOrganization = (id) => request.get(`/organizations/${id}`)
export const updateOrganization = (id, data) => request.put(`/organizations/${id}`, data)
export const listOrgTypes = () => request.get('/organizations/types')
