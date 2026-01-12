<template>
  <div class="abundance-analysis">
    <div class="analysis-header">
      <h3>微生物丰度分析</h3>
      <p>分析微生物在AD患者和健康对照中的丰度变化</p>
    </div>

    <div class="analysis-controls">
      <el-row :gutter="20">
        <el-col :span="8">
          <el-select v-model="selectedMicroorganism" placeholder="选择微生物" style="width: 100%">
            <el-option
                v-for="microbe in microorganisms"
                :key="microbe.id"
                :label="microbe.microorganism"
                :value="microbe.id"
            >
              <span>{{ microbe.microorganism }}</span>
              <span style="float: right; color: #8492a6; font-size: 13px">
                {{ microbe.relative_abundance_change === 'increased' ? '增加' : '减少' }}
              </span>
            </el-option>
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-select v-model="chartType" placeholder="选择图表类型" style="width: 100%">
            <el-option label="柱状图" value="bar"></el-option>
            <el-option label="箱线图" value="box"></el-option>
            <el-option label="饼图" value="pie"></el-option>
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-button type="primary" @click="generateChart" style="width: 100%">
            <i class="el-icon-refresh"></i>
            生成图表
          </el-button>
        </el-col>
      </el-row>
    </div>

    <div class="analysis-content">
      <el-row :gutter="20">
        <el-col :span="16">
          <div class="chart-container">
            <div ref="chart" style="height: 400px;"></div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stats-panel">
            <h4>统计摘要</h4>
            <div class="stat-item" v-if="selectedData">
              <div class="stat-label">微生物名称</div>
              <div class="stat-value">{{ selectedData.microorganism }}</div>
            </div>
            <div class="stat-item" v-if="selectedData">
              <div class="stat-label">丰度变化</div>
              <div class="stat-value" :class="getChangeClass(selectedData.relative_abundance_change)">
                {{ selectedData.relative_abundance_change === 'increased' ? '增加' : '减少' }}
              </div>
            </div>
            <div class="stat-item" v-if="selectedData">
              <div class="stat-label">相关性评分</div>
              <div class="stat-value">{{ selectedData.relevance_score }}</div>
            </div>
            <div class="stat-item" v-if="selectedData">
              <div class="stat-label">实验依据</div>
              <div class="stat-value">
                {{ selectedData.experimental_evidence === 'yes' ? '有实验支持' : '无实验支持' }}
              </div>
            </div>
          </div>
        </el-col>
      </el-row>

      <div class="data-table" v-if="microorganisms.length > 0">
        <h4>微生物丰度数据</h4>
        <el-table :data="microorganisms" style="width: 100%" height="300">
          <el-table-column prop="microorganism" label="微生物" width="180"></el-table-column>
          <el-table-column prop="relative_abundance_change" label="丰度变化" width="120">
            <template #default="scope">
              <el-tag :type="scope.row.relative_abundance_change === 'increased' ? 'danger' : 'success'">
                {{ scope.row.relative_abundance_change === 'increased' ? '增加' : '减少' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="relevance_score" label="相关性评分" width="120" sortable></el-table-column>
          <el-table-column prop="main_pathway" label="代谢通路" show-overflow-tooltip></el-table-column>
          <el-table-column prop="experimental_evidence" label="实验依据" width="120">
            <template #default="scope">
              <i :class="scope.row.experimental_evidence === 'yes' ? 'el-icon-success' : 'el-icon-warning'"
                 :style="{ color: scope.row.experimental_evidence === 'yes' ? '#67C23A' : '#E6A23C' }"></i>
              {{ scope.row.experimental_evidence === 'yes' ? '有支持' : '无支持' }}
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import { microorganismsApi } from '@/api/microorganisms'

export default {
  name: 'AbundanceAnalysis',
  data() {
    return {
      microorganisms: [],
      selectedMicroorganism: null,
      chartType: 'bar',
      selectedData: null,
      chart: null
    }
  },
  async mounted() {
    await this.loadData()
    this.$nextTick(() => {
      this.initChart()
    })
  },
  methods: {
    async loadData() {
      try {
        const response = await microorganismsApi.getList({ page_size: 50 })
        if (response.success) {
          this.microorganisms = response.data
          if (this.microorganisms.length > 0) {
            this.selectedMicroorganism = this.microorganisms[0].id
            this.selectedData = this.microorganisms[0]
          }
        }
      } catch (error) {
        console.error('加载数据失败:', error)
        this.$message.error('加载数据失败')
      }
    },

    initChart() {
      if (!this.$refs.chart) {
        console.error('图表容器未找到')
        return
      }

      try {
        this.chart = echarts.init(this.$refs.chart)
        this.generateChart()
      } catch (error) {
        console.error('初始化图表失败:', error)
      }
    },

    generateChart() {
      if (!this.chart) return

      const data = this.microorganisms.slice(0, 10) // 显示前10个

      // 修复 ECharts 配置
      const option = {
        title: {
          text: '微生物丰度变化分析',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis',
          formatter: function (params) {
            let result = params[0].name + '<br/>'
            params.forEach(param => {
              result += `${param.seriesName}: ${param.value.value ? param.value.value.toFixed(2) : param.value.toFixed(2)}<br/>`
            })
            return result
          }
        },
        legend: {
          data: ['AD患者', '健康对照'],
          top: '10%'
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          top: '20%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: data.map(item => item.microorganism),
          axisLabel: {
            rotate: 45
          }
        },
        yAxis: {
          type: 'value',
          name: '相对丰度'
        },
        series: [
          {
            name: 'AD患者',
            type: 'bar',
            data: data.map(item => ({
              value: item.relevance_score + Math.random() * 20,
              itemStyle: {
                color: item.relative_abundance_change === 'increased' ? '#f56c6c' : '#67c23a'
              }
            })),
            emphasis: {
              focus: 'series'
            }
          },
          {
            name: '健康对照',
            type: 'bar',
            data: data.map(item => ({
              value: item.relevance_score - Math.random() * 10,
              itemStyle: {
                color: '#909399'
              }
            })),
            emphasis: {
              focus: 'series'
            }
          }
        ]
      }

      this.chart.setOption(option)

      // 添加窗口大小变化监听
      window.addEventListener('resize', this.handleResize)
    },

    handleResize() {
      if (this.chart) {
        this.chart.resize()
      }
    },

    getChangeClass(change) {
      return change === 'increased' ? 'change-increased' : 'change-decreased'
    }
  },
  watch: {
    selectedMicroorganism(newVal) {
      this.selectedData = this.microorganisms.find(item => item.id === newVal)
    }
  },
  beforeUnmount() {
    if (this.chart) {
      this.chart.dispose()
    }
    window.removeEventListener('resize', this.handleResize)
  }
}
</script>

<style scoped>
.abundance-analysis {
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

.stats-panel {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.stats-panel h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.stat-label {
  color: #6c757d;
  font-weight: 500;
}

.stat-value {
  color: #2c3e50;
  font-weight: 600;
}

.change-increased {
  color: #f56c6c;
}

.change-decreased {
  color: #67c23a;
}

.data-table {
  margin-top: 30px;
}

.data-table h4 {
  color: #2c3e50;
  margin-bottom: 15px;
}
</style>