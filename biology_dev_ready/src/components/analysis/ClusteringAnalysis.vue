<template>
  <div class="clustering-analysis">
    <div class="analysis-header">
      <h3>微生物聚类分析</h3>
      <p>发现阿尔茨海默病患者的微生物群落亚型</p>
    </div>

    <div class="clustering-controls">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-select v-model="clusteringMethod" placeholder="聚类方法" style="width: 100%">
            <el-option label="K-means" value="kmeans"></el-option>
            <el-option label="层次聚类" value="hierarchical"></el-option>
            <el-option label="DBSCAN" value="dbscan"></el-option>
            <el-option label="高斯混合模型" value="gmm"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-input-number
              v-model="nClusters"
              :min="2"
              :max="10"
              :step="1"
              label="聚类数量"
              style="width: 100%"
          ></el-input-number>
        </el-col>
        <el-col :span="6">
          <el-select v-model="visualizationMethod" placeholder="可视化方法" style="width: 100%">
            <el-option label="t-SNE" value="tsne"></el-option>
            <el-option label="PCA" value="pca"></el-option>
            <el-option label="UMAP" value="umap"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-button type="primary" @click="performClustering" style="width: 100%" :loading="clustering">
            <i class="mdi mdi-chart-tree"></i>
            {{ clustering ? '聚类中...' : '执行聚类' }}
          </el-button>
        </el-col>
      </el-row>
    </div>

    <div class="analysis-content">
      <el-row :gutter="20">
        <el-col :span="16">
          <div class="clustering-visualization">
            <el-tabs v-model="activeVisualization">
              <el-tab-pane label="聚类图" name="clusters">
                <div ref="clusterChart" style="height: 400px;"></div>
              </el-tab-pane>
              <el-tab-pane label="轮廓分析" name="silhouette">
                <div ref="silhouetteChart" style="height: 400px;"></div>
              </el-tab-pane>
              <el-tab-pane label="聚类热图" name="heatmap">
                <div ref="heatmapChart" style="height: 400px;"></div>
              </el-tab-pane>
            </el-tabs>
          </div>
        </el-col>

        <el-col :span="8">
          <div class="clustering-metrics">
            <h4>聚类质量评估</h4>
            <div class="metric-cards">
              <div class="metric-card">
                <div class="metric-icon silhouette">
                  <i class="mdi mdi-chart-bell-curve"></i>
                </div>
                <div class="metric-info">
                  <div class="metric-value">{{ clusteringResults.silhouetteScore.toFixed(3) }}</div>
                  <div class="metric-label">轮廓系数</div>
                  <div class="metric-interpretation">
                    {{ interpretSilhouette(clusteringResults.silhouetteScore) }}
                  </div>
                </div>
              </div>

              <div class="metric-card">
                <div class="metric-icon calinski">
                  <i class="mdi mdi-chart-bar"></i>
                </div>
                <div class="metric-info">
                  <div class="metric-value">{{ Math.round(clusteringResults.calinskiScore) }}</div>
                  <div class="metric-label">Calinski-Harabasz</div>
                  <div class="metric-interpretation">聚类分离度</div>
                </div>
              </div>

              <div class="metric-card">
                <div class="metric-icon davies">
                  <i class="mdi mdi-chart-scatter-plot"></i>
                </div>
                <div class="metric-info">
                  <div class="metric-value">{{ clusteringResults.daviesScore.toFixed(3) }}</div>
                  <div class="metric-label">Davies-Bouldin</div>
                  <div class="metric-interpretation">值越小越好</div>
                </div>
              </div>
            </div>
          </div>

          <div class="cluster-composition">
            <h4>亚型特征分析</h4>
            <el-table :data="clusterCharacteristics" height="250" style="width: 100%">
              <el-table-column prop="cluster" label="亚型" width="80">
                <template #default="scope">
                  <span class="cluster-badge" :style="{ backgroundColor: getClusterColor(scope.row.cluster) }">
                    {{ scope.row.cluster }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="size" label="样本数" width="80"></el-table-column>
              <el-table-column prop="dominantMicrobe" label="优势菌" width="120"></el-table-column>
              <el-table-column prop="riskLevel" label="风险等级">
                <template #default="scope">
                  <el-tag :type="getRiskTagType(scope.row.riskLevel)" size="small">
                    {{ scope.row.riskLevel }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-col>
      </el-row>

      <!-- 亚型详细分析 -->
      <div class="subtype-analysis">
        <h4>患者亚型详细分析</h4>
        <el-row :gutter="20">
          <el-col :span="12">
            <div class="subtype-card">
              <h5>亚型特征对比</h5>
              <div ref="subtypeChart" style="height: 300px;"></div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="clinical-correlations">
              <h5>临床特征关联</h5>
              <div class="correlation-list">
                <div v-for="correlation in clinicalCorrelations" :key="correlation.feature" class="correlation-item">
                  <div class="correlation-feature">{{ correlation.feature }}</div>
                  <div class="correlation-bar">
                    <div class="bar-container">
                      <div
                          class="bar-fill"
                          :style="{ width: Math.abs(correlation.strength * 100) + '%' }"
                          :class="{ positive: correlation.strength > 0, negative: correlation.strength < 0 }"
                      ></div>
                    </div>
                    <div class="correlation-value">
                      {{ (correlation.strength > 0 ? '+' : '') + correlation.strength.toFixed(3) }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'ClusteringAnalysis',
  data() {
    return {
      clusteringMethod: 'kmeans',
      nClusters: 3,
      visualizationMethod: 'tsne',
      activeVisualization: 'clusters',
      clustering: false,

      clusteringResults: {
        silhouetteScore: 0.68,
        calinskiScore: 245.6,
        daviesScore: 0.45
      },

      clusterCharacteristics: [
        { cluster: 1, size: 52, dominantMicrobe: 'Bacteroides', riskLevel: '高风险' },
        { cluster: 2, size: 67, dominantMicrobe: 'Lactobacillus', riskLevel: '中等风险' },
        { cluster: 3, size: 37, dominantMicrobe: 'Bifidobacterium', riskLevel: '低风险' }
      ],

      clinicalCorrelations: [
        { feature: 'MMSE评分', strength: -0.234 },
        { feature: '年龄', strength: 0.187 },
        { feature: '病程', strength: 0.312 },
        { feature: '炎症指标', strength: 0.278 },
        { feature: '认知下降率', strength: 0.415 }
      ],

      clusterChart: null,
      silhouetteChart: null,
      heatmapChart: null,
      subtypeChart: null
    }
  },
  mounted() {
    this.initCharts()
    this.performClustering()
  },
  methods: {
    initCharts() {
      this.clusterChart = echarts.init(this.$refs.clusterChart)
      this.silhouetteChart = echarts.init(this.$refs.silhouetteChart)
      this.heatmapChart = echarts.init(this.$refs.heatmapChart)
      this.subtypeChart = echarts.init(this.$refs.subtypeChart)
    },

    async performClustering() {
      this.clustering = true

      // 模拟聚类计算
      await new Promise(resolve => setTimeout(resolve, 1500))

      // 更新聚类结果
      this.clusteringResults = {
        silhouetteScore: 0.65 + Math.random() * 0.1,
        calinskiScore: 200 + Math.random() * 100,
        daviesScore: 0.4 + Math.random() * 0.2
      }

      this.updateCharts()
      this.clustering = false
      this.$message.success('聚类分析完成！')
    },

    updateCharts() {
      this.updateClusterChart()
      this.updateSilhouetteChart()
      this.updateHeatmapChart()
      this.updateSubtypeChart()
    },

    updateClusterChart() {
      // 生成模拟聚类数据
      const data = []
      const clusterColors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57']

      for (let cluster = 0; cluster < this.nClusters; cluster++) {
        for (let i = 0; i < 30; i++) {
          data.push({
            name: `样本${cluster * 30 + i + 1}`,
            value: [
              cluster * 2 + Math.random() * 1.5 - 0.75,
              cluster * 2 + Math.random() * 1.5 - 0.75
            ],
            cluster: cluster + 1
          })
        }
      }

      const option = {
        title: {
          text: '患者微生物亚型聚类',
          left: 'center'
        },
        tooltip: {
          formatter: function(params) {
            return `样本: ${params.data.name}<br>亚型: ${params.data.cluster}`
          }
        },
        legend: {
          data: Array.from({length: this.nClusters}, (_, i) => `亚型 ${i + 1}`),
          top: '10%'
        },
        xAxis: {
          type: 'value',
          name: 't-SNE 1'
        },
        yAxis: {
          type: 'value',
          name: 't-SNE 2'
        },
        series: Array.from({length: this.nClusters}, (_, clusterIndex) => ({
          name: `亚型 ${clusterIndex + 1}`,
          type: 'scatter',
          data: data.filter(d => d.cluster === clusterIndex + 1),
          symbolSize: 8,
          itemStyle: {
            color: clusterColors[clusterIndex % clusterColors.length]
          },
          emphasis: {
            focus: 'series'
          }
        }))
      }

      this.clusterChart.setOption(option)
    },

    updateSilhouetteChart() {
      // 模拟轮廓分析图
      const option = {
        title: {
          text: '轮廓分析图',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          top: '10%',
          containLabel: true
        },
        xAxis: {
          type: 'value',
          name: '轮廓系数',
          min: -1,
          max: 1
        },
        yAxis: {
          type: 'category',
          data: Array.from({length: 50}, (_, i) => `样本${i + 1}`)
        },
        series: [{
          name: '轮廓系数',
          type: 'bar',
          data: Array.from({length: 50}, () => (Math.random() - 0.5) * 2),
          itemStyle: {
            color: function(params) {
              return params.value > 0 ? '#4ecdc4' : '#ff6b6b'
            }
          },
          label: {
            show: true,
            position: 'right',
            formatter: '{c}'
          }
        }]
      }

      this.silhouetteChart.setOption(option)
    },

    updateHeatmapChart() {
      // 模拟聚类热图
      const microbes = ['Bacteroides', 'Escherichia', 'Lactobacillus', 'Bifidobacterium', 'Clostridium']
      const clusters = Array.from({length: this.nClusters}, (_, i) => `亚型 ${i + 1}`)

      const data = []
      microbes.forEach((microbe, i) => {
        clusters.forEach((cluster, j) => {
          data.push([j, i, Math.random()])
        })
      })

      const option = {
        title: {
          text: '微生物丰度热图',
          left: 'center'
        },
        tooltip: {
          position: 'top'
        },
        grid: {
          height: '80%',
          top: '10%'
        },
        xAxis: {
          type: 'category',
          data: clusters,
          splitArea: {
            show: true
          }
        },
        yAxis: {
          type: 'category',
          data: microbes,
          splitArea: {
            show: true
          }
        },
        visualMap: {
          min: 0,
          max: 1,
          calculable: true,
          orient: 'vertical',
          left: 'right',
          top: 'center',
          inRange: {
            color: ['#4575b4', '#74add1', '#abd9e9', '#e0f3f8', '#fee090', '#fdae61', '#f46d43', '#d73027']
          }
        },
        series: [{
          name: '丰度',
          type: 'heatmap',
          data: data,
          label: {
            show: true,
            formatter: function(params) {
              return params.data[2].toFixed(2)
            }
          },
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      }

      this.heatmapChart.setOption(option)
    },

    updateSubtypeChart() {
      const microbes = ['Bacteroides', 'Escherichia', 'Lactobacillus', 'Bifidobacterium']
      const option = {
        title: {
          text: '亚型微生物特征',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        legend: {
          data: Array.from({length: this.nClusters}, (_, i) => `亚型 ${i + 1}`),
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
          type: 'value'
        },
        yAxis: {
          type: 'category',
          data: microbes
        },
        series: Array.from({length: this.nClusters}, (_, clusterIndex) => ({
          name: `亚型 ${clusterIndex + 1}`,
          type: 'bar',
          data: microbes.map(() => Math.random() * 100),
          itemStyle: {
            color: this.getClusterColor(clusterIndex + 1)
          }
        }))
      }

      this.subtypeChart.setOption(option)
    },

    getClusterColor(cluster) {
      const colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57']
      return colors[(cluster - 1) % colors.length]
    },

    getRiskTagType(riskLevel) {
      const types = {
        '高风险': 'danger',
        '中等风险': 'warning',
        '低风险': 'success'
      }
      return types[riskLevel] || 'info'
    },

    interpretSilhouette(score) {
      if (score > 0.7) return '聚类结构清晰'
      if (score > 0.5) return '聚类结构合理'
      if (score > 0.25) return '聚类结构较弱'
      return '聚类结构不明显'
    }
  },
  beforeUnmount() {
    [this.clusterChart, this.silhouetteChart, this.heatmapChart, this.subtypeChart].forEach(chart => {
      if (chart) chart.dispose()
    })
  }
}
</script>

<style scoped>
.clustering-analysis {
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

.clustering-controls {
  margin-bottom: 30px;
}

.clustering-visualization {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.clustering-metrics {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.clustering-metrics h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.metric-cards {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.metric-card {
  display: flex;
  align-items: center;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #667eea;
}

.metric-icon {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
  color: white;
  font-size: 1.5rem;
}

.metric-icon.silhouette {
  background: linear-gradient(135deg, #4ecdc4, #44a08d);
}

.metric-icon.calinski {
  background: linear-gradient(135deg, #ff6b6b, #ee5a52);
}

.metric-icon.davies {
  background: linear-gradient(135deg, #45b7d1, #3a9cb8);
}

.metric-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.metric-label {
  color: #6c757d;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.metric-interpretation {
  color: #28a745;
  font-size: 0.8rem;
  font-weight: 500;
}

.cluster-composition {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.cluster-composition h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.cluster-badge {
  display: inline-block;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  color: white;
  text-align: center;
  line-height: 30px;
  font-weight: 600;
}

.subtype-analysis {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-top: 20px;
}

.subtype-analysis h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.subtype-card, .clinical-correlations {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  height: 350px;
}

.subtype-card h5, .clinical-correlations h5 {
  color: #2c3e50;
  margin-bottom: 15px;
}

.correlation-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.correlation-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.correlation-feature {
  color: #6c757d;
  font-weight: 500;
  width: 100px;
}

.correlation-bar {
  display: flex;
  align-items: center;
  flex: 1;
  gap: 10px;
}

.bar-container {
  flex: 1;
  height: 8px;
  background: #e9ecef;
  border-radius: 4px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
}

.bar-fill.positive {
  background: linear-gradient(90deg, #4ecdc4, #44a08d);
}

.bar-fill.negative {
  background: linear-gradient(90deg, #ff6b6b, #ee5a52);
}

.correlation-value {
  color: #6c757d;
  font-weight: 600;
  width: 60px;
  text-align: right;
}
</style>