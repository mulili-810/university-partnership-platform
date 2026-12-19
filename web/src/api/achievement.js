import request from './request'

export const listAchievementTypes = () => request.get('/achievements/types')
export const listAchievements = (params) => request.get('/achievements', { params })
export const listMyAchievements = (params) => request.get('/achievements/mine', { params })
export const getAchievement = (id) => request.get(`/achievements/${id}`)
export const createAchievement = (data) => request.post('/achievements', data)
export const updateAchievement = (id, data) => request.put(`/achievements/${id}`, data)
export const deleteAchievement = (id) => request.delete(`/achievements/${id}`)
