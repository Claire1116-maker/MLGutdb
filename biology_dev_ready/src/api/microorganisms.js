import axios from 'axios'

// 确保这个URL与后端运行地址一致
const API_BASE_URL = 'http://127.0.0.1:5000/api'

const apiClient = axios.create({
    baseURL: API_BASE_URL,
    timeout: 10000,
    headers: {
        'Content-Type': 'application/json'
    }
})

// 添加请求拦截器用于调试
apiClient.interceptors.request.use(
    (config) => {
        console.log('发起API请求:', config.method?.toUpperCase(), config.url)
        console.log('请求参数:', config.params)
        return config
    },
    (error) => {
        console.error('请求配置错误:', error)
        return Promise.reject(error)
    }
)

// 添加响应拦截器用于调试
apiClient.interceptors.response.use(
    (response) => {
        console.log('API响应成功:', response.status, response.data)
        return response
    },
    (error) => {
        console.error('API响应错误:', error)
        if (error.response) {
            console.error('错误状态:', error.response.status)
            console.error('错误数据:', error.response.data)
        } else if (error.request) {
            console.error('无响应 received:', error.request)
        } else {
            console.error('错误信息:', error.message)
        }
        return Promise.reject(error)
    }
)

export const microorganismsApi = {
    getList(params = {}) {
        return apiClient.get('/microorganisms', { params })
            .then(response => response.data)
    },

    getDetail(id) {
        return apiClient.get(`/microorganisms/${id}`)
            .then(response => response.data)
    },

    create(data) {
        return apiClient.post('/microorganisms', data)
            .then(response => response.data)
    },

    update(id, data) {
        return apiClient.put(`/microorganisms/${id}`, data)
            .then(response => response.data)
    },

    delete(id) {
        return apiClient.delete(`/microorganisms/${id}`)
            .then(response => response.data)
    },

    batchDelete(ids) {
        return apiClient.delete('/microorganisms/batch', { data: { ids } })
            .then(response => response.data)
    }
}