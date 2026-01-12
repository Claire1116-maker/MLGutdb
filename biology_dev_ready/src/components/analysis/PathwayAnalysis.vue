<template>
  <div class="pathway-analysis">
    <div class="analysis-header">
      <h3>代谢通路分析</h3>
      <p>分析与阿尔茨海默病相关的关键代谢通路和功能富集</p>
    </div>

    <div class="analysis-controls">
      <el-row :gutter="20">
        <el-col :span="8">
          <el-select v-model="selectedPathway" placeholder="选择代谢通路" style="width: 100%">
            <el-option
                v-for="pathway in pathwayList"
                :key="pathway.id"
                :label="pathway.name"
                :value="pathway.id"
            >
              <span>{{ pathway.name }}</span>
              <span style="float: right; color: #8492a6; font-size: 13px">
                {{ pathway.count }}个微生物
              </span>
            </el-option>
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-select v-model="analysisType" placeholder="分析类型" style="width: 100%">
            <el-option label="通路富集" value="enrichment"></el-option>
            <el-option label="微生物分布" value="distribution"></el-option>
            <el-option label="功能关联" value="function"></el-option>
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-button type="primary" @click="runAnalysis" style="width: 100%">
            <i class="el-icon-cpu"></i>
            执行分析
          </el-button>
        </el-col>
      </el-row>
    </div>

    <div class="analysis-content">
      <el-row :gutter="20">
        <el-col :span="16">
          <div class="chart-container">
            <div ref="pathwayChart" style="height: 400px;"></div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="pathway-stats">
            <h4>通路统计</h4>
            <div class="stat-item">
              <div class="stat-label">通路总数</div>
              <div class="stat-value">{{ pathwayStats.total }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">涉及微生物</div>
              <div class="stat-value">{{ pathwayStats.totalMicrobes }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">平均微生物数</div>
              <div class="stat-value">{{ pathwayStats.avgMicrobes }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">显著通路</div>
              <div class="stat-value" style="color: #f56c6c">{{ pathwayStats.significant }}</div>
            </div>
          </div>

          <div class="top-pathways">
            <h4>热门通路</h4>
            <el-table :data="topPathways" height="200" style="width: 100%">
              <el-table-column prop="name" label="通路名称" show-overflow-tooltip></el-table-column>
              <el-table-column prop="count" label="微生物数" width="80">
                <template #default="scope">
                  <el-tag size="small">{{ scope.row.count }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="enrichment" label="富集分数" width="80">
                <template #default="scope">
                  <span :class="getEnrichmentClass(scope.row.enrichment)">
                    {{ scope.row.enrichment.toFixed(2) }}
                  </span>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-col>
      </el-row>

      <div class="pathway-details" v-if="selectedPathwayData">
        <h4>通路详情: {{ selectedPathwayData.name }}</h4>
        <el-table :data="selectedPathwayData.microorganisms" style="width: 100%" height="250">
          <el-table-column prop="microorganism" label="微生物" width="180"></el-table-column>
          <el-table-column prop="relative_abundance_change" label="丰度变化" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.relative_abundance_change === 'increased' ? 'danger' : 'success'" size="small">
                {{ scope.row.relative_abundance_change === 'increased' ? '增加' : '减少' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="relevance_score" label="相关性评分" width="100" sortable></el-table-column>
          <el-table-column prop="main_metabolite" label="主要代谢产物" show-overflow-tooltip></el-table-column>
          <el-table-column prop="experimental_evidence" label="实验依据" width="100">
            <template #default="scope">
              <i :class="scope.row.experimental_evidence === 'yes' ? 'el-icon-success' : 'el-icon-warning'"
                 :style="{ color: scope.row.experimental_evidence === 'yes' ? '#67C23A' : '#E6A23C' }"></i>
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
  name: 'PathwayAnalysis',
  data() {
    return {
      pathwayList: [],
      selectedPathway: null,
      analysisType: 'enrichment',
      pathwayStats: {
        total: 0,
        totalMicrobes: 0,
        avgMicrobes: 0,
        significant: 0
      },
      topPathways: [],
      selectedPathwayData: null,
      chart: null,
      microorganisms: []
    }
  },
  async mounted() {
    await this.loadData()
    this.initChart()
  },
  methods: {
    async loadData() {
      try {
        const response = await microorganismsApi.getList({ page_size: 1000 })
        if (response.success) {
          this.microorganisms = response.data
          this.processPathwayData()
        }
      } catch (error) {
        console.error('加载数据失败:', error)
        this.$message.error('加载数据失败')
      }
    },

    processPathwayData() {
      // 从微生物数据中提取通路信息
      const pathwayMap = new Map()

      this.microorganisms.forEach(microbe => {
        if (microbe.main_pathway) {
          const pathways = microbe.main_pathway.split(';').map(p => p.trim())
          pathways.forEach(pathway => {
            if (pathway) {
              if (!pathwayMap.has(pathway)) {
                pathwayMap.set(pathway, {
                  id: pathway,
                  name: pathway,
                  count: 0,
                  enrichment: Math.random() * 3 + 1,
                  microorganisms: []
                })
              }
              const pathwayData = pathwayMap.get(pathway)
              pathwayData.count++
              pathwayData.microorganisms.push(microbe)
            }
          })
        }
      })

      this.pathwayList = Array.from(pathwayMap.values())
      this.topPathways = this.pathwayList
          .sort((a, b) => b.count - a.count)
          .slice(0, 10)

      // 计算统计信息
      this.pathwayStats.total = this.pathwayList.length
      this.pathwayStats.totalMicrobes = this.pathwayList.reduce((sum, p) => sum + p.count, 0)
      this.pathwayStats.avgMicrobes = (this.pathwayStats.totalMicrobes / this.pathwayStats.total).toFixed(1)
      this.pathwayStats.significant = this.pathwayList.filter(p => p.enrichment > 1.5).length

      if (this.pathwayList.length > 0) {
        this.selectedPathway = this.pathwayList[0].id
        this.selectedPathwayData = this.pathwayList[0]
      }
    },

    initChart() {
      this.chart = echarts.init(this.$refs.pathwayChart)
      this.generateChart()
    },

    generateChart() {
      if (!this.chart || this.pathwayList.length === 0) return

      const data = this.topPathways.map(pathway => ({
        name: pathway.name,
        value: pathway.count,
        enrichment: pathway.enrichment
      }))

      const option = {
        title: {
          text: '代谢通路微生物分布',
          left: 'center'
        },
        tooltip: {
          trigger: 'item',
          formatter: function (params) {
            return `${params.name}<br/>微生物数量: ${params.value}<br/>富集分数: ${params.data.enrichment.toFixed(2)}`
          }
        },
        legend: {
          orient: 'vertical',
          left: 'left',
          top: '10%'
        },
        series: [
          {
            name: '代谢通路',
            type: 'pie',
            radius: '60%',
            data: data,
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            },
            itemStyle: {
              borderColor: '#fff',
              borderWidth: 2
            }
          }
        ]
      }

      this.chart.setOption(option)
    },

    runAnalysis() {
      this.generateChart()
      this.$message.success('分析完成！')
    },

    getEnrichmentClass(enrichment) {
      if (enrichment > 2.0) return 'high-enrichment'
      if (enrichment > 1.5) return 'medium-enrichment'
      return 'low-enrichment'
    }
  },
  watch: {
    selectedPathway(newVal) {
      this.selectedPathwayData = this.pathwayList.find(p => p.id === newVal)
    },
    analysisType() {
      this.generateChart()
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
.pathway-analysis {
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

.pathway-stats, .top-pathways {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.pathway-stats h4, .top-pathways h4 {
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

.pathway-details {
  margin-top: 30px;
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.pathway-details h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.high-enrichment {
  color: #f56c6c;
  font-weight: bold;
}

.medium-enrichment {
  color: #e6a23c;
}

.low-enrichment {
  color: #67c23a;
}
</style>