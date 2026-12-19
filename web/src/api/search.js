import request from './request'

export const globalSearch = (keyword) => request.get('/search', { params: { keyword } })
