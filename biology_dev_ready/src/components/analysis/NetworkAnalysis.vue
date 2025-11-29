<template>
  <div class="network-analysis">
    <div class="analysis-controls">
      <el-card class="control-panel">
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="control-item">
              <label>网络类型</label>
              <el-select v-model="networkType" style="width: 100%">
                <el-option label="共现网络" value="cooccurrence"></el-option>
                <el-option label="相关性网络" value="correlation"></el-option>
                <el-option label="相互作用网络" value="interaction"></el-option>
              </el-select>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="control-item">
              <label>相关性阈值</label>
              <el-input-number
                  v-model="correlationThreshold"
                  :min="0.1"
                  :max="0.9"
                  :step="0.1"
                  style="width: 100%"
              ></el-input-number>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="control-item">
              <label>布局算法</label>
              <el-select v-model="layoutAlgorithm" style="width: 100%">
                <el-option label="力导向布局" value="force"></el-option>
                <el-option label="圆形布局" value="circular"></el-option>
                <el-option label="层次布局" value="hierarchical"></el-option>
              </el-select>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="control-item">
              <label>&nbsp;</label>
              <el-button
                  type="primary"
                  @click="generateNetwork"
                  style="width: 100%"
                  :loading="loading"
              >
                <i class="el-icon-cpu"></i>
                生成网络
              </el-button>
            </div>
          </el-col>
        </el-row>
      </el-card>
    </div>

    <div class="analysis-results">
      <el-row :gutter="20">
        <el-col :span="16">
          <el-card class="network-panel">
            <template #header>
              <span>微生物相互作用网络</span>
              <div style="float: right;">
                <el-button-group size="small">
                  <el-button @click="zoomIn">
                    <i class="el-icon-zoom-in"></i>
                  </el-button>
                  <el-button @click="zoomOut">
                    <i class="el-icon-zoom-out"></i>
                  </el-button>
                  <el-button @click="resetZoom">
                    <i class="el-icon-refresh"></i>
                  </el-button>
                </el-button-group>
              </div>
            </template>
            <div ref="networkChart" style="height: 600px;"></div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card class="network-stats-panel">
            <template #header>
              <span>网络统计</span>
            </template>
            <div class="statistics">
              <div class="stat-item">
                <div class="stat-label">节点数</div>
                <div class="stat-value">{{ networkStats.nodes }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">边数</div>
                <div class="stat-value">{{ networkStats.edges }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">网络密度</div>
                <div class="stat-value">{{ networkStats.density }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">平均度</div>
                <div class="stat-value">{{ networkStats.averageDegree }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">模块性</div>
                <div class="stat-value">{{ networkStats.modularity }}</div>
              </div>
            </div>
          </el-card>

          <el-card class="centrality-panel" style="margin-top: 20px;">
            <template #header>
              <span>中心性分析 (Top 10)</span>
            </template>
            <el-table :data="topCentrality" height="400" style="width: 100%">
              <el-table-column prop="name" label="微生物" width="120"></el-table-column>
              <el-table-column prop="degree" label="度中心性" width="100" sortable>
                <template #default="scope">
                  <span style="color: #667eea; font-weight: 600;">
                    {{ scope.row.degree }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="betweenness" label="中介中心性" width="120" sortable>
                <template #default="scope">
                  {{ scope.row.betweenness.toFixed(3) }}
                </template>
              </el-table-column>
              <el-table-column prop="closeness" label="接近中心性" width="120" sortable>
                <template #default="scope">
                  {{ scope.row.closeness.toFixed(3) }}
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <div class="network-details" style="margin-top: 20px;">
      <el-card>
        <template #header>
          <span>网络详细信息</span>
        </template>
        <el-tabs v-model="activeTab">
          <el-tab-pane label="节点信息" name="nodes">
            <el-table :data="nodeData" style="width: 100%" height="300">
              <el-table-column prop="name" label="微生物" width="150"></el-table-column>
              <el-table-column prop="group" label="模块" width="100">
                <template #default="scope">
                  <el-tag :type="getModuleTagType(scope.row.group)">
                    模块 {{ scope.row.group }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="degree" label="度" width="80" sortable></el-table-column>
              <el-table-column prop="betweenness" label="中介中心性" width="120" sortable>
                <template #default="scope">
                  {{ scope.row.betweenness.toFixed(3) }}
                </template>
              </el-table-column>
              <el-table-column prop="abundance_change" label="丰度变化" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.abundance_change === 'increased' ? 'danger' : 'success'">
                    {{ scope.row.abundance_change === 'increased' ? '增加' : '减少' }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
          <el-tab-pane label="边信息" name="edges">
            <el-table :data="edgeData" style="width: 100%" height="300">
              <el-table-column prop="source" label="源节点" width="120"></el-table-column>
              <el-table-column prop="target" label="目标节点" width="120"></el-table-column>
              <el-table-column prop="value" label="相关性" width="100" sortable>
                <template #default="scope">
                  <span :class="getCorrelationClass(scope.row.value)">
                    {{ scope.row.value.toFixed(3) }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="type" label="关系类型" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.value > 0 ? 'danger' : 'success'">
                    {{ scope.row.value > 0 ? '正相关' : '负相关' }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
        </el-tabs>
      </el-card>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'NetworkAnalysis',
  data() {
    return {
      networkType: 'cooccurrence',
      correlationThreshold: 0.5,
      layoutAlgorithm: 'force',
      loading: false,
      activeTab: 'nodes',
      networkStats: {
        nodes: 0,
        edges: 0,
        density: 0,
        averageDegree: 0,
        modularity: 0
      },
      nodeData: [],
      edgeData: [],
      topCentrality: [],
      networkChart: null
    }
  },
  mounted() {
    this.$nextTick(() => {
      this.initNetwork()
      this.generateMockNetwork()
    })
  },
  methods: {
    initNetwork() {
      this.networkChart = echarts.init(this.$refs.networkChart)
      // 添加窗口大小变化监听
      window.addEventListener('resize', this.handleResize)
    },
    handleResize() {
      if (this.networkChart) {
        this.networkChart.resize()
      }
    },
    generateMockNetwork() {
      // 生成模拟的网络数据
      const nodes = [
        'Bacteroides', 'Escherichia', 'Lactobacillus', 'Bifidobacterium',
        'Clostridium', 'Streptococcus', 'Enterococcus', 'Klebsiella',
        'Pseudomonas', 'Staphylococcus', 'Proteus', 'Salmonella',
        'Shigella', 'Campylobacter', 'Helicobacter'
      ]

      this.nodeData = nodes.map((name, index) => ({
        name: name,
        group: Math.floor(Math.random() * 3) + 1,
        degree: Math.floor(Math.random() * 10) + 1,
        betweenness: Math.random(),
        closeness: Math.random(),
        abundance_change: Math.random() > 0.5 ? 'increased' : 'decreased',
        symbolSize: Math.floor(Math.random() * 20) + 10
      }))

      // 生成边数据
      this.edgeData = []
      for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {
          if (Math.random() > 0.7) { // 30%的概率生成边
            const value = (Math.random() - 0.5) * 2
            if (Math.abs(value) > this.correlationThreshold) {
              this.edgeData.push({
                source: nodes[i],
                target: nodes[j],
                value: value,
                type: value > 0 ? 'positive' : 'negative'
              })
            }
          }
        }
      }

      this.calculateNetworkStats()
      this.updateNetworkChart()
    },

    calculateNetworkStats() {
      const nodes = this.nodeData.length
      const edges = this.edgeData.length
      const maxEdges = nodes * (nodes - 1) / 2
      const totalDegree = this.nodeData.reduce((sum, node) => sum + node.degree, 0)

      this.networkStats = {
        nodes: nodes,
        edges: edges,
        density: (edges / maxEdges).toFixed(3),
        averageDegree: (totalDegree / nodes).toFixed(2),
        modularity: (Math.random() * 0.3 + 0.2).toFixed(3)
      }

      // 计算中心性排名
      this.topCentrality = [...this.nodeData]
          .sort((a, b) => b.degree - a.degree)
          .slice(0, 10)
    },

    updateNetworkChart() {
      if (!this.networkChart) return

      const categories = [
        { name: '模块1' },
        { name: '模块2' },
        { name: '模块3' }
      ]

      // 准备节点数据，确保每个节点都有正确的类别
      const nodes = this.nodeData.map(node => ({
        name: node.name,
        category: node.group - 1,
        symbolSize: node.symbolSize || 20,
        degree: node.degree,
        itemStyle: {
          color: this.getNodeColor(node.group)
        },
        label: {
          show: true,
          position: 'inside',
          formatter: '{b}'
        }
      }))

      // 准备边数据
      const links = this.edgeData.map(link => ({
        source: link.source,
        target: link.target,
        value: link.value,
        lineStyle: {
          color: link.value > 0 ? '#f56c6c' : '#67c23a',
          width: Math.abs(link.value) * 3,
          curveness: 0.1
        }
      }))

      const option = {
        title: {
          text: '微生物相互作用网络',
          top: 'top',
          left: 'center'
        },
        tooltip: {
          formatter: function (params) {
            if (params.dataType === 'node') {
              return `微生物: ${params.data.name}<br/>度: ${params.data.degree}<br/>模块: 模块${params.data.category + 1}`
            } else {
              return `关系: ${params.data.source} - ${params.data.target}<br/>相关性: ${params.data.value.toFixed(3)}`
            }
          }
        },
        legend: {
          data: categories.map(a => a.name),
          top: 'bottom',
          orient: 'horizontal'
        },
        series: [{
          name: '微生物网络',
          type: 'graph',
          layout: this.layoutAlgorithm,
          data: nodes,
          links: links,
          categories: categories,
          roam: true,
          focusNodeAdjacency: true,
          lineStyle: {
            color: 'source',
            curveness: 0.1
          },
          emphasis: {
            focus: 'adjacency',
            lineStyle: {
              width: 3
            }
          },
          label: {
            show: true,
            position: 'inside',
            formatter: '{b}'
          }
        }]
      }

      this.networkChart.setOption(option)
    },
    getNodeColor(group) {
      const colors = ['#667eea', '#f093fb', '#4facfe']
      return colors[group - 1] || '#909399'
    },

    getModuleTagType(group) {
      const types = ['', 'success', 'warning']
      return types[group - 1] || 'info'
    },

    getCorrelationClass(value) {
      if (value > 0.7) return 'strong-positive'
      if (value > 0.3) return 'moderate-positive'
      if (value < -0.7) return 'strong-negative'
      if (value < -0.3) return 'moderate-negative'
      return 'weak-correlation'
    },

    async generateNetwork() {
      this.loading = true
      try {
        await new Promise(resolve => setTimeout(resolve, 1000))
        this.generateMockNetwork()
        this.$message.success('网络生成完成！')
      } catch (error) {
        this.$message.error('网络生成失败')
      } finally {
        this.loading = false
      }
    },

    zoomIn() {
      if (this.networkChart) {
        this.networkChart.dispatchAction({
          type: 'zoom',
          scale: 1.2
        })
      }
    },

    zoomOut() {
      if (this.networkChart) {
        this.networkChart.dispatchAction({
          type: 'zoom',
          scale: 0.8
        })
      }
    },

    resetZoom() {
      if (this.networkChart) {
        this.networkChart.dispatchAction({
          type: 'restore'
        })
      }
    }
  },
  beforeUnmount() {
    if (this.networkChart) {
      this.networkChart.dispose()
    }
    window.removeEventListener('resize', this.handleResize)
  }
}
</script>

<style scoped>
.network-analysis {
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

.network-panel {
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

/* 相关性样式 */
.strong-positive {
  color: #f56c6c;
  font-weight: bold;
}

.moderate-positive {
  color: #e6a23c;
}

.strong-negative {
  color: #67c23a;
  font-weight: bold;
}

.moderate-negative {
  color: #909399;
}

.weak-correlation {
  color: #c0c4cc;
}
</style>