<template>
  <div class="differential-analysis">
    <div class="analysis-controls">
      <el-card class="control-panel">
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="control-item">
              <label>统计方法</label>
              <el-select v-model="analysisMethod" style="width: 100%">
                <el-option label="t检验" value="t-test"></el-option>
                <el-option label="Wilcoxon检验" value="wilcoxon"></el-option>
                <el-option label="DESeq2" value="deseq2"></el-option>
              </el-select>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="control-item">
              <label>P值阈值</label>
              <el-input-number
                  v-model="pValueThreshold"
                  :min="0.001"
                  :max="0.1"
                  :step="0.01"
                  style="width: 100%"
              ></el-input-number>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="control-item">
              <label>倍数变化阈值</label>
              <el-input-number
                  v-model="foldChangeThreshold"
                  :min="1"
                  :max="10"
                  :step="0.5"
                  style="width: 100%"
              ></el-input-number>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="control-item">
              <label>&nbsp;</label>
              <el-button
                  type="primary"
                  @click="runAnalysis"
                  style="width: 100%"
                  :loading="loading"
              >
                <i class="el-icon-cpu"></i>
                执行分析
              </el-button>
            </div>
          </el-col>
        </el-row>
      </el-card>
    </div>

    <div class="analysis-results">
      <el-row :gutter="20">
        <el-col :span="16">
          <el-card class="chart-panel">
            <template #header>
              <span>差异分析结果可视化</span>
            </template>
            <div class="chart-tabs">
              <el-radio-group v-model="activeChart" @change="updateChart">
                <el-radio-button label="volcano">火山图</el-radio-button>
                <el-radio-button label="ma">MA图</el-radio-button>
                <el-radio-button label="heatmap">热图</el-radio-button>
              </el-radio-group>
            </div>
            <div ref="chart" style="height: 400px; margin-top: 20px;"></div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card class="stats-panel">
            <template #header>
              <span>分析统计</span>
            </template>
            <div class="statistics">
              <div class="stat-item">
                <div class="stat-label">总微生物数</div>
                <div class="stat-value">{{ statistics.totalMicrobes }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">差异微生物</div>
                <div class="stat-value" style="color: #f56c6c;">
                  {{ statistics.differentialMicrobes }}
                </div>
              </div>
              <div class="stat-item">
                <div class="stat-label">上调微生物</div>
                <div class="stat-value" style="color: #f56c6c;">
                  {{ statistics.upregulated }}
                </div>
              </div>
              <div class="stat-item">
                <div class="stat-label">下调微生物</div>
                <div class="stat-value" style="color: #67c23a;">
                  {{ statistics.downregulated }}
                </div>
              </div>
              <div class="stat-item">
                <div class="stat-label">富集倍数</div>
                <div class="stat-value">{{ statistics.enrichmentRatio }}</div>
              </div>
            </div>
          </el-card>

          <el-card class="top-results-panel" style="margin-top: 20px;">
            <template #header>
              <span>显著差异微生物 (Top 10)</span>
            </template>
            <el-table :data="topResults" height="300" style="width: 100%">
              <el-table-column prop="microorganism" label="微生物" width="120"></el-table-column>
              <el-table-column prop="log2FoldChange" label="log2FC" width="100">
                <template #default="scope">
                  <span :class="getFoldChangeClass(scope.row.log2FoldChange)">
                    {{ scope.row.log2FoldChange.toFixed(2) }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="pValue" label="P值" width="100">
                <template #default="scope">
                  <span :class="getPValueClass(scope.row.pValue)">
                    {{ scope.row.pValue.toFixed(4) }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="fdr" label="FDR" width="100">
                <template #default="scope">
                  <span :class="getPValueClass(scope.row.fdr)">
                    {{ scope.row.fdr.toFixed(4) }}
                  </span>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <div class="full-results" style="margin-top: 20px;">
      <el-card>
        <template #header>
          <span>完整结果</span>
          <el-button
              type="primary"
              size="small"
              style="float: right;"
              @click="exportResults"
          >
            <i class="el-icon-download"></i>
            导出结果
          </el-button>
        </template>
        <el-table
            :data="analysisResults"
            style="width: 100%"
            height="400"
            v-loading="loading"
        >
          <el-table-column prop="microorganism" label="微生物" width="150" fixed></el-table-column>
          <el-table-column prop="microorganism_id" label="微生物ID" width="120"></el-table-column>
          <el-table-column prop="baseMean" label="平均丰度" width="100" sortable>
            <template #default="scope">
              {{ scope.row.baseMean.toFixed(2) }}
            </template>
          </el-table-column>
          <el-table-column prop="log2FoldChange" label="log2倍数变化" width="130" sortable>
            <template #default="scope">
              <span :class="getFoldChangeClass(scope.row.log2FoldChange)">
                {{ scope.row.log2FoldChange.toFixed(3) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="pValue" label="P值" width="100" sortable>
            <template #default="scope">
              <span :class="getPValueClass(scope.row.pValue)">
                {{ scope.row.pValue.toFixed(4) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="fdr" label="FDR" width="100" sortable>
            <template #default="scope">
              <span :class="getPValueClass(scope.row.fdr)">
                {{ scope.row.fdr.toFixed(4) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="significance" label="显著性" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.significance === 'up' ? 'danger' : 'success'">
                {{ scope.row.significance === 'up' ? '上调' : '下调' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="relative_abundance_change" label="丰度变化" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.relative_abundance_change === 'increased' ? 'danger' : 'success'">
                {{ scope.row.relative_abundance_change === 'increased' ? '增加' : '减少' }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import { microorganismsApi } from '@/api/microorganisms'

export default {
  name: 'DifferentialAnalysis',
  data() {
    return {
      analysisMethod: 'wilcoxon',
      pValueThreshold: 0.05,
      foldChangeThreshold: 2,
      activeChart: 'volcano',
      loading: false,
      analysisResults: [],
      statistics: {
        totalMicrobes: 0,
        differentialMicrobes: 0,
        upregulated: 0,
        downregulated: 0,
        enrichmentRatio: 0
      },
      chart: null
    }
  },
  computed: {
    topResults() {
      return this.analysisResults
          .filter(item => item.significance !== 'ns')
          .slice(0, 10)
    }
  },
  async mounted() {
    await this.loadData()
    this.initChart()
  },
  methods: {
    async loadData() {
      try {
        const response = await microorganismsApi.getList({ page_size: 100 })
        if (response.success) {
          this.generateMockResults(response.data)
        }
      } catch (error) {
        console.error('加载数据失败:', error)
        this.$message.error('加载数据失败')
      }
    },

    generateMockResults(data) {
      // 生成模拟的差异分析结果
      this.analysisResults = data.map((item, index) => {
        const log2FC = (Math.random() - 0.5) * 4
        const pValue = Math.random() * 0.1
        const fdr = pValue * (1 + Math.random() * 0.5)

        let significance = 'ns'
        if (pValue < this.pValueThreshold && Math.abs(log2FC) > Math.log2(this.foldChangeThreshold)) {
          significance = log2FC > 0 ? 'up' : 'down'
        }

        return {
          ...item,
          baseMean: Math.random() * 1000,
          log2FoldChange: log2FC,
          pValue: pValue,
          fdr: fdr,
          significance: significance
        }
      })

      this.calculateStatistics()
    },

    calculateStatistics() {
      const total = this.analysisResults.length
      const differential = this.analysisResults.filter(item => item.significance !== 'ns').length
      const upregulated = this.analysisResults.filter(item => item.significance === 'up').length
      const downregulated = this.analysisResults.filter(item => item.significance === 'down').length

      this.statistics = {
        totalMicrobes: total,
        differentialMicrobes: differential,
        upregulated: upregulated,
        downregulated: downregulated,
        enrichmentRatio: (differential / total * 100).toFixed(1)
      }
    },

    initChart() {
      this.chart = echarts.init(this.$refs.chart)
      this.updateChart()
    },

    updateChart() {
      if (!this.chart) return

      const option = this.getChartOption()
      this.chart.setOption(option)
    },

    getChartOption() {
      const significantData = this.analysisResults.filter(item => item.significance !== 'ns')
      const nonSignificantData = this.analysisResults.filter(item => item.significance === 'ns')

      if (this.activeChart === 'volcano') {
        return {
          title: {
            text: '火山图 - 差异表达分析',
            left: 'center'
          },
          tooltip: {
            trigger: 'item',
            formatter: function (params) {
              return `${params.data.name}<br/>log2FC: ${params.data.value[0].toFixed(2)}<br/>-log10(P): ${params.data.value[1].toFixed(2)}`
            }
          },
          xAxis: {
            type: 'value',
            name: 'log2(Fold Change)',
            nameLocation: 'middle',
            nameGap: 30
          },
          yAxis: {
            type: 'value',
            name: '-log10(P value)',
            nameLocation: 'middle',
            nameGap: 30
          },
          series: [
            {
              name: '非显著',
              type: 'scatter',
              data: nonSignificantData.map(item => ({
                name: item.microorganism,
                value: [item.log2FoldChange, -Math.log10(item.pValue)],
                itemStyle: { color: '#ccc' }
              })),
              symbolSize: 8
            },
            {
              name: '上调',
              type: 'scatter',
              data: significantData.filter(item => item.significance === 'up').map(item => ({
                name: item.microorganism,
                value: [item.log2FoldChange, -Math.log10(item.pValue)],
                itemStyle: { color: '#f56c6c' }
              })),
              symbolSize: 10
            },
            {
              name: '下调',
              type: 'scatter',
              data: significantData.filter(item => item.significance === 'down').map(item => ({
                name: item.microorganism,
                value: [item.log2FoldChange, -Math.log10(item.pValue)],
                itemStyle: { color: '#67c23a' }
              })),
              symbolSize: 10
            }
          ],
          legend: {
            data: ['上调', '下调', '非显著'],
            top: '10%'
          }
        }
      }

      // 其他图表类型的实现...
      return {}
    },

    async runAnalysis() {
      this.loading = true
      try {
        // 模拟分析过程
        await new Promise(resolve => setTimeout(resolve, 2000))
        this.generateMockResults(this.analysisResults)
        this.updateChart()
        this.$message.success('分析完成！')
      } catch (error) {
        this.$message.error('分析失败')
      } finally {
        this.loading = false
      }
    },

    getFoldChangeClass(foldChange) {
      if (foldChange > 1) return 'fold-change-up'
      if (foldChange < -1) return 'fold-change-down'
      return 'fold-change-ns'
    },

    getPValueClass(pValue) {
      if (pValue < 0.001) return 'p-value-very-sig'
      if (pValue < 0.01) return 'p-value-sig'
      if (pValue < 0.05) return 'p-value-marginal'
      return 'p-value-ns'
    },

    exportResults() {
      this.$message.info('导出功能开发中...')
    }
  },
  beforeUnmount() {
    if (this.chart) {
      this.chart.dispose()
    }
  }
}
</script>

<style scoped>
.differential-analysis {
  padding: 20px;
}

.control-panel {
  margin-bottom: 20px;
}

.control-item label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #2c3e50;
}

.chart-tabs {
  margin-bottom: 20px;
}

.statistics {
  padding: 10px 0;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.stat-label {
  color: #6c757d;
  font-weight: 500;
}

.stat-value {
  color: #2c3e50;
  font-weight: 600;
  font-size: 1.1rem;
}

/* 样式类 */
.fold-change-up {
  color: #f56c6c;
  font-weight: 600;
}

.fold-change-down {
  color: #67c23a;
  font-weight: 600;
}

.fold-change-ns {
  color: #909399;
}

.p-value-very-sig {
  color: #f56c6c;
  font-weight: bold;
}

.p-value-sig {
  color: #e6a23c;
  font-weight: 600;
}

.p-value-marginal {
  color: #67c23a;
}

.p-value-ns {
  color: #909399;
}
</style>