import request from './request'

// 作者选择下拉：返回审核通过的教师/学生
export const listUserOptions = (params) => request.get('/users/options', { params })
