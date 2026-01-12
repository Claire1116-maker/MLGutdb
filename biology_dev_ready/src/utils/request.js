// src/utils/request.js
import axios from 'axios'
import { Message } from 'element-ui'

// 创建axios实例
const service = axios.create({
    baseURL: process.env.VUE_APP_BASE_API || 'http://127.0.0.1:5000',
    timeout: 10000
})

// 请求拦截器
service.interceptors.request.use(
    config => {
        console.log('发送请求:', config.method, config.url, config.params || config.data)
        return config
    },
    error => {
        console.error('请求错误:', error)
        return Promise.reject(error)
    }
)

// 响应拦截器
service.interceptors.response.use(
    response => {
        console.log('收到响应:', response.data)
        return response.data
    },
    error => {
        console.error('响应错误:', error)
        Message({
            message: error.message || '请求错误',
            type: 'error',
            duration: 5 * 1000
        })
        return Promise.reject(error)
    }
)

export default service