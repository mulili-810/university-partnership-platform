import request from './request'

export const register = (data) => request.post('/auth/register', data)
export const login = (username, password) => request.post('/auth/login', { username, password })
export const getMe = () => request.get('/auth/me')
export const updateProfile = (data) => request.put('/user/profile', data)
export const resubmit = () => request.post('/user/resubmit')
