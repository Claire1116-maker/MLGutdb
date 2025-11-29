<template>
  <div class="microorganisms-page">
    <SimpleHeader />

    <main class="main-content">
      <!-- 页面标题区域 -->
      <section class="page-header">
        <div class="container">
          <div class="header-content">
            <div class="title-section">
              <h1 class="page-title">阿尔茨海默病相关微生物数据库</h1>
              <p class="page-subtitle">探索肠道微生物与阿尔茨海默病的关联机制</p>
            </div>
            <div class="header-actions">
              <el-button @click="exportData" icon="el-icon-download">
                导出数据
              </el-button>
            </div>
          </div>
        </div>
      </section>

      <!-- 筛选和搜索区域 -->
      <section class="filters-section">
        <div class="container">
          <el-card class="filters-card">
            <el-form :inline="true" :model="filters" class="demo-form-inline">
              <el-form-item label="微生物名称">
                <el-input
                    v-model="filters.microorganism"
                    placeholder="输入微生物名称"
                    clearable
                    @keyup.enter="loadData"
                ></el-input>
              </el-form-item>

              <el-form-item label="丰度变化">
                <el-select v-model="filters.relative_abundance_change" placeholder="选择变化方向" clearable>
                  <el-option label="增加" value="increased"></el-option>
                  <el-option label="减少" value="decreased"></el-option>
                </el-select>
              </el-form-item>

              <el-form-item label="显著性">
                <el-select v-model="filters.significance_level" placeholder="选择显著性" clearable>
                  <el-option label="显著" value="significant"></el-option>
                  <el-option label="不明确" value="unclear"></el-option>
                  <el-option label="未知" value="unknown"></el-option>
                </el-select>
              </el-form-item>

              <el-form-item label="实验依据">
                <el-select v-model="filters.experimental_evidence" placeholder="选择实验依据" clearable>
                  <el-option label="有实验支持" value="yes"></el-option>
                  <el-option label="无实验支持" value="no"></el-option>
                </el-select>
              </el-form-item>

              <el-form-item label="最小评分">
                <el-input-number
                    v-model="filters.min_score"
                    :min="0"
                    :max="100"
                    placeholder="0"
                ></el-input-number>
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="loadData" :loading="loading" icon="el-icon-search">
                  搜索
                </el-button>
                <el-button @click="resetFilters" icon="el-icon-refresh">
                  重置
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </div>
      </section>

      <!-- 数据展示区域 -->
      <section class="data-section">
        <div class="container">
          <el-card>
            <template #header>
              <div class="table-header">
                <div class="table-info">
                  <span class="table-title">微生物数据列表</span>
                  <span class="table-stats">共 {{ pagination.total }} 条记录</span>
                </div>
                <div class="table-actions">
                  <el-button size="small" @click="loadData" icon="el-icon-refresh">
                    刷新
                  </el-button>
                </div>
              </div>
            </template>

            <el-table
                :data="tableData"
                v-loading="loading"
                style="width: 100%"
                @sort-change="handleSortChange"
            >
              <el-table-column
                  prop="microorganism"
                  label="微生物"
                  width="180"
                  sortable
                  fixed
              >
                <template #default="scope">
                  <div class="microorganism-cell">
                    <div class="microorganism-name">{{ scope.row.microorganism }}</div>
                    <div class="microorganism-id">{{ scope.row.microorganism_id }}</div>
                  </div>
                </template>
              </el-table-column>

              <el-table-column
                  prop="relative_abundance_change"
                  label="丰度变化"
                  width="120"
                  align="center"
                  sortable
              >
                <template #default="scope">
                  <el-tag
                      :type="scope.row.relative_abundance_change === 'increased' ? 'danger' : 'success'"
                      effect="dark"
                  >
                    {{ scope.row.relative_abundance_change === 'increased' ? '增加' : '减少' }}
                  </el-tag>
                </template>
              </el-table-column>

              <el-table-column
                  prop="relevance_score"
                  label="相关性评分"
                  width="150"
                  sortable
                  align="center"
              >
                <template #default="scope">
                  <div class="score-cell">
                    <div class="score-value">{{ scope.row.relevance_score }}</div>
                    <div class="score-bar">
                      <div
                          class="score-progress"
                          :style="{ width: scope.row.relevance_score + '%' }"
                          :class="getScoreClass(scope.row.relevance_score)"
                      ></div>
                    </div>
                  </div>
                </template>
              </el-table-column>

              <el-table-column
                  prop="main_pathway"
                  label="主要代谢通路"
                  min-width="200"
                  show-overflow-tooltip
              >
                <template #default="scope">
                  <span v-if="scope.row.main_pathway">{{ scope.row.main_pathway }}</span>
                  <span v-else class="no-data">-</span>
                </template>
              </el-table-column>

              <el-table-column
                  prop="main_metabolite"
                  label="主要代谢产物"
                  min-width="180"
                  show-overflow-tooltip
              >
                <template #default="scope">
                  <span v-if="scope.row.main_metabolite">{{ scope.row.main_metabolite }}</span>
                  <span v-else class="no-data">-</span>
                </template>
              </el-table-column>

              <el-table-column
                  prop="significance_level"
                  label="显著性水平"
                  width="120"
                  align="center"
                  sortable
              >
                <template #default="scope">
                  <el-tag
                      :type="getSignificanceType(scope.row.significance_level)"
                      effect="light"
                  >
                    {{ getSignificanceText(scope.row.significance_level) }}
                  </el-tag>
                </template>
              </el-table-column>

              <el-table-column
                  prop="experimental_evidence"
                  label="实验依据"
                  width="120"
                  align="center"
              >
                <template #default="scope">
                  <el-tag
                      :type="scope.row.experimental_evidence === 'yes' ? 'success' : 'info'"
                      effect="light"
                  >
                    {{ scope.row.experimental_evidence === 'yes' ? '有实验支持' : '无实验支持' }}
                  </el-tag>
                </template>
              </el-table-column>

              <el-table-column
                  label="操作"
                  width="100"
                  align="center"
                  fixed="right"
              >
                <template #default="scope">
                  <el-button
                      type="text"
                      size="small"
                      @click="viewDetail(scope.row)"
                      icon="el-icon-view"
                  >
                    详情
                  </el-button>
                </template>
              </el-table-column>
            </el-table>

            <!-- 分页 -->
            <div class="pagination-container">
              <el-pagination
                  @size-change="handleSizeChange"
                  @current-change="handleCurrentChange"
                  :current-page="pagination.currentPage"
                  :page-sizes="[10, 20, 50, 100]"
                  :page-size="pagination.pageSize"
                  layout="total, sizes, prev, pager, next, jumper"
                  :total="pagination.total"
              ></el-pagination>
            </div>
          </el-card>
        </div>
      </section>
    </main>

    <!-- 详情对话框 -->
    <el-dialog
        :title="currentDetail ? currentDetail.microorganism + ' - 详细信息' : ''"
        v-model="detailVisible"
        width="800px"
    >
      <div v-if="currentDetail" class="detail-content">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="微生物名称">{{ currentDetail.microorganism }}</el-descriptions-item>
          <el-descriptions-item label="微生物ID">{{ currentDetail.microorganism_id }}</el-descriptions-item>
          <el-descriptions-item label="丰度变化">
            <el-tag :type="currentDetail.relative_abundance_change === 'increased' ? 'danger' : 'success'">
              {{ currentDetail.relative_abundance_change === 'increased' ? '增加' : '减少' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="相关性评分">{{ currentDetail.relevance_score }}</el-descriptions-item>
          <el-descriptions-item label="主要代谢通路">{{ currentDetail.main_pathway || '-' }}</el-descriptions-item>
          <el-descriptions-item label="主要代谢产物">{{ currentDetail.main_metabolite || '-' }}</el-descriptions-item>
          <el-descriptions-item label="实验依据">
            <el-tag :type="currentDetail.experimental_evidence === 'yes' ? 'success' : 'info'">
              {{ currentDetail.experimental_evidence === 'yes' ? '有实验支持' : '无实验支持' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="显著性水平">
            <el-tag :type="getSignificanceType(currentDetail.significance_level)">
              {{ getSignificanceText(currentDetail.significance_level) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="PubMed ID">{{ currentDetail.pubmed_id || '-' }}</el-descriptions-item>
          <el-descriptions-item label="倍数变化">{{ currentDetail.fold_change || '-' }}</el-descriptions-item>
          <el-descriptions-item label="P值">{{ currentDetail.p_value || '-' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import SimpleHeader from '@/components/SimpleHeader.vue'
import { microorganismsApi } from '@/api/microorganisms'

export default {
  name: 'Microorganisms',
  components: {
    SimpleHeader
  },
  data() {
    return {
      loading: false,
      tableData: [],

      // 筛选条件
      filters: {
        microorganism: '',
        relative_abundance_change: '',
        significance_level: '',
        experimental_evidence: '',
        min_score: 0
      },

      // 分页
      pagination: {
        currentPage: 1,
        pageSize: 20,
        total: 0
      },

      // 排序
      sort: {
        prop: 'relevance_score',
        order: 'descending'
      },

      // 对话框控制
      detailVisible: false,

      // 当前详情数据
      currentDetail: null
    }
  },
  mounted() {
    this.loadData()
  },
  methods: {
    // 加载数据
    async loadData() {
      this.loading = true
      try {
        const params = {
          page: this.pagination.currentPage,
          page_size: this.pagination.pageSize,
          ...this.filters,
          sort_by: this.sort.prop,
          sort_order: this.sort.order
        }

        const response = await microorganismsApi.getList(params)

        if (response.success) {
          this.tableData = response.data
          this.pagination.total = response.pagination.total
        } else {
          this.$message.error('加载数据失败: ' + response.error)
        }

      } catch (error) {
        console.error('加载数据失败:', error)
        this.$message.error('加载数据失败: ' + error.message)
      } finally {
        this.loading = false
      }
    },

    // 分页处理
    handleSizeChange(size) {
      this.pagination.pageSize = size
      this.pagination.currentPage = 1
      this.loadData()
    },

    handleCurrentChange(page) {
      this.pagination.currentPage = page
      this.loadData()
    },

    // 排序处理
    handleSortChange({ prop, order }) {
      this.sort.prop = prop
      this.sort.order = order
      this.loadData()
    },

    // 重置筛选
    resetFilters() {
      this.filters = {
        microorganism: '',
        relative_abundance_change: '',
        significance_level: '',
        experimental_evidence: '',
        min_score: 0
      }
      this.pagination.currentPage = 1
      this.loadData()
    },

    // 查看详情
    viewDetail(row) {
      this.currentDetail = row
      this.detailVisible = true
    },

    // 导出数据
    async exportData() {
      try {
        const response = await microorganismsApi.getList({
          page_size: 10000
        })

        if (response.success) {
          this.downloadCSV(response.data, 'mlgutdb_microorganisms.csv')
          this.$message.success('导出成功')
        } else {
          this.$message.error('导出失败: ' + response.error)
        }
      } catch (error) {
        this.$message.error('导出失败: ' + error.message)
      }
    },

    // 下载CSV
    downloadCSV(data, filename = 'data.csv') {
      if (!data || data.length === 0) {
        this.$message.warning('没有数据可导出')
        return
      }

      const headers = Object.keys(data[0])
      let csvContent = '\uFEFF' + headers.join(',') + '\n'

      data.forEach(item => {
        const row = headers.map(header => {
          let value = item[header] || ''
          if (typeof value === 'string' && value.includes(',')) {
            value = `"${value}"`
          }
          return value
        })
        csvContent += row.join(',') + '\n'
      })

      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
      const link = document.createElement('a')
      const url = URL.createObjectURL(blob)

      link.setAttribute('href', url)
      link.setAttribute('download', filename)
      link.style.visibility = 'hidden'

      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    },

    // 工具函数
    getSignificanceType(level) {
      const types = {
        significant: 'success',
        unclear: 'warning',
        unknown: 'info'
      }
      return types[level] || 'info'
    },

    getSignificanceText(level) {
      const texts = {
        significant: '显著',
        unclear: '不明确',
        unknown: '未知'
      }
      return texts[level] || level
    },

    getScoreClass(score) {
      if (score >= 80) return 'score-high'
      if (score >= 60) return 'score-medium'
      return 'score-low'
    }
  }
}
</script>

<style scoped>
.microorganisms-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  margin-top: 80px;
}

/* 页面标题区域 */
.page-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 2rem 0;
  color: white;
  position: relative;
  overflow: hidden;
}

.page-header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image:
      radial-gradient(circle at 20% 80%, rgba(120, 119, 198, 0.3) 0%, transparent 50%),
      radial-gradient(circle at 80% 20%, rgba(255, 119, 198, 0.3) 0%, transparent 50%);
  pointer-events: none;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative;
  z-index: 2;
}

.title-section {
  flex: 1;
}

.page-title {
  font-size: 2.2rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
}

.page-subtitle {
  font-size: 1.1rem;
  opacity: 0.9;
}

.header-actions {
  display: flex;
  gap: 1rem;
}

/* 筛选区域 */
.filters-section {
  padding: 1.5rem 0;
  background: #f8f9fa;
}

.filters-card {
  border: none;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

/* 数据表格区域 */
.data-section {
  padding: 1.5rem 0 3rem;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-info {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.table-title {
  font-size: 1.2rem;
  font-weight: 600;
  color: #303133;
}

.table-stats {
  font-size: 0.9rem;
  color: #909399;
}

.table-actions {
  display: flex;
  gap: 0.5rem;
}

.microorganism-cell {
  line-height: 1.4;
}

.microorganism-name {
  font-weight: 600;
  color: #303133;
}

.microorganism-id {
  font-size: 0.85rem;
  color: #909399;
}

/* 评分单元格样式 */
.score-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.score-value {
  font-weight: 600;
  color: #303133;
}

.score-bar {
  width: 100%;
  height: 6px;
  background-color: #f0f0f0;
  border-radius: 3px;
  overflow: hidden;
}

.score-progress {
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s ease;
}

.score-high {
  background: linear-gradient(90deg, #f56c6c, #e6a23c);
}

.score-medium {
  background: linear-gradient(90deg, #e6a23c, #67c23a);
}

.score-low {
  background: linear-gradient(90deg, #67c23a, #909399);
}

.no-data {
  color: #c0c4cc;
  font-style: italic;
}

.pagination-container {
  margin-top: 1.5rem;
  display: flex;
  justify-content: flex-end;
}

/* 详情内容样式 */
.detail-content {
  padding: 10px 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    text-align: center;
    gap: 1.5rem;
  }

  .page-title {
    font-size: 1.8rem;
  }

  .header-actions {
    flex-wrap: wrap;
    justify-content: center;
  }

  .table-header {
    flex-direction: column;
    gap: 1rem;
    align-items: stretch;
  }

  .table-actions {
    justify-content: center;
  }

  .demo-form-inline {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .el-form-item {
    margin-bottom: 0;
  }
}
</style>