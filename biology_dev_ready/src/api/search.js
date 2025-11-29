// src/api/search.js
import request from '@/utils/request'

const BASE_URL = 'http://127.0.0.1:5000/api'

export const searchApi = {
    // 搜索微生物
    searchMicroorganisms(params) {
        return request({
            url: `${BASE_URL}/search/microorganisms`,
            method: 'get',
            params
        })
    }
}