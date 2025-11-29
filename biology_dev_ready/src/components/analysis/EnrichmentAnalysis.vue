<template>
  <div class="enrichment-analysis">
    <div class="analysis-header">
      <h2>功能富集分析</h2>
      <p>KEGG/GO通路富集和功能分析</p>
    </div>

    <div class="analysis-controls">
      <el-card>
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="control-item">
              <label>数据库</label>
              <el-select v-model="database" style="width: 100%">
                <el-option label="KEGG通路" value="kegg"></el-option>
                <el-option label="GO生物过程" value="go-bp"></el-option>
                <el-option label="GO分子功能" value="go-mf"></el-option>
                <el-option label="GO细胞组分" value="go-cc"></el-option>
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
              <label>FDR阈值</label>
              <el-input-number
                  v-model="fdrThreshold"
                  :min="0.01"
                  :max="0.2"
                  :step="0.01"
                  style="width: 100%"
              ></el-input-number>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="control-item">
              <label>&nbsp;</label>
              <el-button
                  type="primary"
                  @click="runEnrichment"
                  style="width: 100%"
                  :loading="loading"
              >
                <i class="el-icon-search"></i>
                富集分析
              </el-button>
            </div>
          </el-col>
        </el-row>
      </el-card>
    </div>

    <div class="analysis-results">
      <el-row :gutter="20">
        <el-col :span="16">
          <el-card>
            <template #header>
              <span>富集分析结果可视化</span>
              <el-radio-group v-model="chartType" size="small" style="float: right;">
                <el-radio-button label="bar">条形图</el-radio-button>
                <el-radio-button label="bubble">气泡图</el-radio-button>
              </el-radio-group>
            </template>
            <div ref="chart" style="height: 500px;"></div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card>
            <template #header>
              <span>富集统计</span>
            </template>
            <div class="statistics">
              <div class="stat-item">
                <div class="stat-label">输入基因数</div>
                <div class="stat-value">{{ statistics.inputGenes }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">背景基因数</div>
                <div class="stat-value">{{ statistics.backgroundGenes }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">富集通路数</div>
                <div class="stat-value" style="color: #667eea;">
                  {{ statistics.enrichedPathways }}
                </div>
              </div>
              <div class="stat-item">
                <div class="stat-label">显著通路数</div>
                <div class="stat-value" style="color: #f56c6c;">
                  {{ statistics.significantPathways }}
                </div>
              </div>
            </div>
          </el-card>

          <el-card style="margin-top: 20px;">
            <template #header>
              <span>Top 富集通路</span>
            </template>
            <el-table :data="topPathways" height="400" style="width: 100%">
              <el-table-column prop="pathway" label="通路名称" show-overflow-tooltip></el-table-column>
              <el-table-column prop="pValue" label="P值" width="100" sortable>
                <template #default="scope">
                  <span :class="getPValueClass(scope.row.pValue)">
                    {{ scope.row.pValue.toExponential(2) }}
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
              <el-table-column prop="geneRatio" label="基因比例" width="100">
                <template #default="scope">
                  {{ scope.row.geneRatio }}
                </template>
              </el-table-column>
              <el-table-column prop="count" label="基因数" width="80" sortable></el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'EnrichmentAnalysis',
  data() {
    return {
      database: 'kegg',
      pValueThreshold: 0.05,
      fdrThreshold: 0.1,
      chartType: 'bar',
      loading: false,
      enrichmentResults: [],
      statistics: {
        inputGenes: 0,
        backgroundGenes: 0,
        enrichedPathways: 0,
        significantPathways: 0
      },
      chart: null
    }
  },
  computed: {
    topPathways() {
      return this.enrichmentResults.slice(0, 10)
    }
  },
  mounted() {
    this.initChart()
    this.generateMockData()
  },
  methods: {
    initChart() {
      this.chart = echarts.init(this.$refs.chart)
      this.updateChart()
    },

    generateMockData() {
      // 生成模拟的富集分析结果
      const pathways = [
        '阿尔茨海默病通路',
        '淀粉样蛋白加工通路',
        'Tau蛋白磷酸化通路',
        '神经炎症通路',
        '线粒体功能通路',
        '自噬通路',
        '突触可塑性通路',
        '钙信号通路',
        '氧化应激通路',
        '细胞凋亡通路'
      ]

      this.enrichmentResults = pathways.map((pathway, index) => {
        const pValue = Math.random() * 0.05
        const fdr = pValue * (1 + Math.random())
        const count = Math.floor(Math.random() * 20) + 5
        const geneRatio = `${count}/${Math.floor(Math.random() * 100) + 50}`

        return {
          pathway: pathway,
          pValue: pValue,
          fdr: fdr,
          count: count,
          geneRatio: geneRatio
        }
      }).sort((a, b) => a.pValue - b.pValue)

      this.calculateStatistics()
    },

    calculateStatistics() {
      this.statistics = {
        inputGenes: 156,
        backgroundGenes: 20500,
        enrichedPathways: this.enrichmentResults.length,
        significantPathways: this.enrichmentResults.filter(item => item.fdr < this.fdrThreshold).length
      }
    },

    updateChart() {
      if (!this.chart) return

      const data = this.enrichmentResults.slice(0, 15).map(item => ({
        name: item.pathway,
        value: -Math.log10(item.pValue),
        count: item.count,
        fdr: item.fdr
      })).reverse()

      const option = {
        title: {
          text: '通路富集分析 - 条形图',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          },
          formatter: function (params) {
            const data = params[0]
            return `${data.name}<br/>-log10(P): ${data.value.toFixed(2)}<br/>基因数: ${data.data.count}<br/>FDR: ${data.data.fdr.toFixed(4)}`
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'value',
          name: '-log10(P value)'
        },
        yAxis: {
          type: 'category',
          data: data.map(item => item.name),
          axisLabel: {
            interval: 0,
            formatter: function (value) {
              return value.length > 25 ? value.substring(0, 25) + '...' : value
            }
          }
        },
        series: [
          {
            name: '富集分数',
            type: 'bar',
            data: data,
            itemStyle: {
              color: function(params) {
                return params.data.fdr < 0.05 ? '#f56c6c' : '#667eea'
              }
            },
            label: {
              show: true,
              position: 'right',
              formatter: '{c}'
            }
          }
        ]
      }

      this.chart.setOption(option)
    },

    async runEnrichment() {
      this.loading = true
      try {
        await new Promise(resolve => setTimeout(resolve, 1500))
        this.generateMockData()
        this.updateChart()
        this.$message.success('富集分析完成！')
      } catch (error) {
        this.$message.error('富集分析失败')
      } finally {
        this.loading = false
      }
    },

    getPValueClass(pValue) {
      if (pValue < 0.001) return 'p-value-very-sig'
      if (pValue < 0.01) return 'p-value-sig'
      if (pValue < 0.05) return 'p-value-marginal'
      return 'p-value-ns'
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
.enrichment-analysis {
  padding: 20px;
}

.analysis-header {
  text-align: center;
  margin-bottom: 30px;
}

.analysis-header h2 {
  color: #2c3e50;
  margin-bottom: 10px;
}

.analysis-header p {
  color: #6c757d;
}

.analysis-controls {
  margin-bottom: 30px;
}

.control-item label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #2c3e50;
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