<template>
  <div class="correlation-analysis">
    <div class="analysis-header">
      <h3>微生物相关性分析</h3>
      <p>分析微生物之间的相互关系及其与AD临床指标的相关性</p>
    </div>

    <div class="analysis-controls">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-select v-model="xAxis" placeholder="X轴变量" style="width: 100%">
            <el-option label="微生物丰度" value="abundance"></el-option>
            <el-option label="相关性评分" value="score"></el-option>
            <el-option label="临床指标" value="clinical"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="yAxis" placeholder="Y轴变量" style="width: 100%">
            <el-option label="MMSE评分" value="mmse"></el-option>
            <el-option label="年龄" value="age"></el-option>
            <el-option label="病程" value="duration"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="correlationType" placeholder="相关方法" style="width: 100%">
            <el-option label="Pearson" value="pearson"></el-option>
            <el-option label="Spearman" value="spearman"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-button type="primary" @click="calculateCorrelation" style="width: 100%">
            <i class="el-icon-cpu"></i>
            计算相关性
          </el-button>
        </el-col>
      </el-row>
    </div>

    <div class="analysis-content">
      <el-row :gutter="20">
        <el-col :span="16">
          <div class="chart-container">
            <div ref="scatterChart" style="height: 400px;"></div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="correlation-results">
            <h4>相关性结果</h4>
            <div class="result-item">
              <div class="result-label">相关系数 (r)</div>
              <div class="result-value" :class="getCorrelationClass(correlationResult.r)">
                {{ correlationResult.r ? correlationResult.r.toFixed(3) : '--' }}
              </div>
            </div>
            <div class="result-item">
              <div class="result-label">P值</div>
              <div class="result-value" :class="getPValueClass(correlationResult.p)">
                {{ correlationResult.p ? correlationResult.p.toFixed(4) : '--' }}
              </div>
            </div>
            <div class="result-item">
              <div class="result-label">显著性</div>
              <div class="result-value">
                <el-tag :type="correlationResult.significant ? 'success' : 'info'">
                  {{ correlationResult.significant ? '显著' : '不显著' }}
                </el-tag>
              </div>
            </div>
            <div class="result-item">
              <div class="result-label">样本数量</div>
              <div class="result-value">{{ correlationResult.n || '--' }}</div>
            </div>
          </div>

          <div class="top-correlations">
            <h4>强相关性微生物</h4>
            <el-table :data="topCorrelations" height="200" style="width: 100%">
              <el-table-column prop="microorganism" label="微生物" width="120"></el-table-column>
              <el-table-column prop="correlation" label="相关系数" width="100">
                <template #default="scope">
                  <span :class="getCorrelationClass(scope.row.correlation)">
                    {{ scope.row.correlation.toFixed(3) }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="pvalue" label="P值" width="100">
                <template #default="scope">
                  <span :class="getPValueClass(scope.row.pvalue)">
                    {{ scope.row.pvalue.toFixed(4) }}
                  </span>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'CorrelationAnalysis',
  data() {
    return {
      xAxis: 'abundance',
      yAxis: 'mmse',
      correlationType: 'pearson',
      correlationResult: {},
      topCorrelations: [],
      scatterChart: null
    }
  },
  async mounted() {
    await this.loadData()
    this.initChart()
    this.calculateCorrelation()
  },
  methods: {
    async loadData() {
      // 模拟加载数据
      await this.generateMockData()
    },

    generateMockData() {
      // 生成模拟的相关性数据
      this.topCorrelations = [
        { microorganism: 'Bacteroides', correlation: -0.782, pvalue: 0.0032 },
        { microorganism: 'Escherichia', correlation: 0.654, pvalue: 0.0123 },
        { microorganism: 'Lactobacillus', correlation: -0.598, pvalue: 0.0234 },
        { microorganism: 'Bifidobacterium', correlation: 0.543, pvalue: 0.0345 },
        { microorganism: 'Clostridium', correlation: 0.487, pvalue: 0.0456 }
      ]
    },

    initChart() {
      this.scatterChart = echarts.init(this.$refs.scatterChart)
      this.generateScatterChart()
    },

    calculateCorrelation() {
      // 模拟相关性计算
      const r = (Math.random() - 0.5) * 2
      const p = Math.random() * 0.05

      this.correlationResult = {
        r: r,
        p: p,
        significant: p < 0.05,
        n: 156
      }

      this.generateScatterChart()
    },

    generateScatterChart() {
      if (!this.scatterChart) return

      // 生成模拟散点数据
      const data = []
      for (let i = 0; i < 50; i++) {
        data.push([
          Math.random() * 100,
          Math.random() * 100
        ])
      }

      // 修复 ECharts 配置 - 移除有问题的 axisPointer 配置
      const option = {
        title: {
          text: '微生物丰度与MMSE评分相关性',
          left: 'center'
        },
        tooltip: {
          trigger: 'item',
          formatter: function (params) {
            return `丰度: ${params.value[0].toFixed(2)}<br/>MMSE: ${params.value[1].toFixed(2)}`
          }
        },
        xAxis: {
          type: 'value',
          name: '微生物相对丰度',
          nameLocation: 'middle',
          nameGap: 30
        },
        yAxis: {
          type: 'value',
          name: 'MMSE评分',
          nameLocation: 'middle',
          nameGap: 30
        },
        series: [{
          type: 'scatter',
          data: data,
          symbolSize: 10,
          itemStyle: {
            color: '#667eea'
          },
          emphasis: {
            focus: 'series'
          }
        }]
      }

      this.scatterChart.setOption(option)
    },

    getCorrelationClass(r) {
      if (!r) return ''
      const absR = Math.abs(r)
      if (absR > 0.7) return 'strong-correlation'
      if (absR > 0.4) return 'moderate-correlation'
      return 'weak-correlation'
    },

    getPValueClass(p) {
      if (!p) return ''
      if (p < 0.001) return 'very-significant'
      if (p < 0.01) return 'significant'
      if (p < 0.05) return 'marginally-significant'
      return 'not-significant'
    }
  },
  beforeUnmount() {
    if (this.scatterChart) {
      this.scatterChart.dispose()
    }
  }
}
</script>

<style scoped>
.correlation-analysis {
  padding: 20px;
}

.analysis-header {
  text-align: center;
  margin-bottom: 30px;
}

.analysis-header h3 {
  color: #2c3e50;
  margin-bottom: 10px;
}

.analysis-header p {
  color: #6c757d;
}

.analysis-controls {
  margin-bottom: 30px;
}

.chart-container {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.correlation-results, .top-correlations {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.correlation-results h4, .top-correlations h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.result-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.result-label {
  color: #6c757d;
  font-weight: 500;
}

.result-value {
  color: #2c3e50;
  font-weight: 600;
}

/* 相关性样式 */
.strong-correlation {
  color: #f56c6c;
  font-weight: bold;
}

.moderate-correlation {
  color: #e6a23c;
}

.weak-correlation {
  color: #909399;
}

/* P值样式 */
.very-significant {
  color: #f56c6c;
  font-weight: bold;
}

.significant {
  color: #e6a23c;
}

.marginally-significant {
  color: #67c23a;
}

.not-significant {
  color: #909399;
}
</style>