<template>
  <div class="classification-analysis">
    <div class="analysis-header">
      <h3>AD疾病分类模型</h3>
      <p>基于肠道微生物特征的阿尔茨海默病智能诊断</p>
    </div>

    <div class="model-controls">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-select v-model="selectedModel" placeholder="选择分类模型" style="width: 100%">
            <el-option label="随机森林" value="random_forest"></el-option>
            <el-option label="支持向量机" value="svm"></el-option>
            <el-option label="XGBoost" value="xgboost"></el-option>
            <el-option label="逻辑回归" value="logistic"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="featureSelection" placeholder="特征选择" style="width: 100%">
            <el-option label="全部特征" value="all"></el-option>
            <el-option label="前10个特征" value="top10"></el-option>
            <el-option label="前20个特征" value="top20"></el-option>
            <el-option label="LASSO选择" value="lasso"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-input-number
              v-model="testSize"
              :min="0.1"
              :max="0.5"
              :step="0.1"
              label="测试集比例"
              style="width: 100%"
          ></el-input-number>
        </el-col>
        <el-col :span="6">
          <el-button type="primary" @click="trainModel" style="width: 100%" :loading="training">
            <i class="mdi mdi-brain"></i>
            {{ training ? '训练中...' : '训练模型' }}
          </el-button>
        </el-col>
      </el-row>
    </div>

    <div class="analysis-content">
      <el-row :gutter="20">
        <el-col :span="16">
          <div class="performance-charts">
            <el-tabs v-model="activeChart">
              <el-tab-pane label="ROC曲线" name="roc">
                <div ref="rocChart" style="height: 400px;"></div>
              </el-tab-pane>
              <el-tab-pane label="特征重要性" name="importance">
                <div ref="importanceChart" style="height: 400px;"></div>
              </el-tab-pane>
              <el-tab-pane label="混淆矩阵" name="confusion">
                <div class="confusion-matrix">
                  <div class="matrix-container">
                    <div class="matrix-header">
                      <div class="header-cell"></div>
                      <div class="header-cell">预测阳性</div>
                      <div class="header-cell">预测阴性</div>
                    </div>
                    <div class="matrix-row">
                      <div class="row-header">实际阳性</div>
                      <div class="matrix-cell tp">{{ modelPerformance.confusionMatrix?.tp || 0 }}</div>
                      <div class="matrix-cell fn">{{ modelPerformance.confusionMatrix?.fn || 0 }}</div>
                    </div>
                    <div class="matrix-row">
                      <div class="row-header">实际阴性</div>
                      <div class="matrix-cell fp">{{ modelPerformance.confusionMatrix?.fp || 0 }}</div>
                      <div class="matrix-cell tn">{{ modelPerformance.confusionMatrix?.tn || 0 }}</div>
                    </div>
                  </div>
                </div>
              </el-tab-pane>
            </el-tabs>
          </div>
        </el-col>

        <el-col :span="8">
          <div class="model-performance">
            <h4>模型性能</h4>
            <div class="performance-metrics">
              <div class="metric-item">
                <div class="metric-label">准确率</div>
                <div class="metric-value">{{ (modelPerformance.accuracy * 100).toFixed(1) }}%</div>
                <el-progress
                    :percentage="modelPerformance.accuracy * 100"
                    :color="getProgressColor(modelPerformance.accuracy)"
                    :show-text="false"
                ></el-progress>
              </div>
              <div class="metric-item">
                <div class="metric-label">AUC</div>
                <div class="metric-value">{{ modelPerformance.auc.toFixed(3) }}</div>
                <el-progress
                    :percentage="modelPerformance.auc * 100"
                    :color="getProgressColor(modelPerformance.auc)"
                    :show-text="false"
                ></el-progress>
              </div>
              <div class="metric-item">
                <div class="metric-label">精确率</div>
                <div class="metric-value">{{ (modelPerformance.precision * 100).toFixed(1) }}%</div>
                <el-progress
                    :percentage="modelPerformance.precision * 100"
                    :color="getProgressColor(modelPerformance.precision)"
                    :show-text="false"
                ></el-progress>
              </div>
              <div class="metric-item">
                <div class="metric-label">召回率</div>
                <div class="metric-value">{{ (modelPerformance.recall * 100).toFixed(1) }}%</div>
                <el-progress
                    :percentage="modelPerformance.recall * 100"
                    :color="getProgressColor(modelPerformance.recall)"
                    :show-text="false"
                ></el-progress>
              </div>
              <div class="metric-item">
                <div class="metric-label">F1分数</div>
                <div class="metric-value">{{ modelPerformance.f1.toFixed(3) }}</div>
                <el-progress
                    :percentage="modelPerformance.f1 * 100"
                    :color="getProgressColor(modelPerformance.f1)"
                    :show-text="false"
                ></el-progress>
              </div>
            </div>
          </div>

          <div class="top-features">
            <h4>重要特征</h4>
            <el-table :data="topFeatures" height="200" style="width: 100%">
              <el-table-column prop="microorganism" label="微生物" width="120"></el-table-column>
              <el-table-column prop="importance" label="重要性" width="80">
                <template #default="scope">
                  <span class="importance-value">{{ scope.row.importance.toFixed(3) }}</span>
                </template>
              </el-table-column>
              <el-table-column label="趋势" width="60">
                <template #default="scope">
                  <i :class="scope.row.trend === 'increase' ? 'mdi mdi-arrow-up' : 'mdi mdi-arrow-down'"
                     :style="{ color: scope.row.trend === 'increase' ? '#f56c6c' : '#67c23a' }"></i>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-col>
      </el-row>

      <!-- 实时预测 -->
      <div class="prediction-section">
        <h4>实时预测</h4>
        <el-row :gutter="20">
          <el-col :span="18">
            <div class="feature-inputs">
              <div v-for="feature in selectedFeatures" :key="feature.name" class="feature-input">
                <span class="feature-label">{{ feature.name }}</span>
                <el-slider
                    v-model="feature.values[0]"
                    :min="0"
                    :max="100"
                    :step="1"
                    show-stops
                    show-input
                ></el-slider>
              </div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="prediction-result">
              <div class="result-card" :class="predictionResult.riskLevel">
                <div class="result-title">预测结果</div>
                <div class="result-probability">
                  {{ (predictionResult.probability * 100).toFixed(1) }}%
                </div>
                <div class="result-label">{{ predictionResult.label }}</div>
                <div class="result-confidence">
                  置信度: {{ (predictionResult.confidence * 100).toFixed(1) }}%
                </div>
              </div>
              <el-button
                  type="primary"
                  @click="makePrediction"
                  style="width: 100%; margin-top: 20px;"
                  :disabled="!modelTrained"
              >
                进行预测
              </el-button>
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
  name: 'ClassificationAnalysis',
  data() {
    return {
      selectedModel: 'random_forest',
      featureSelection: 'top10',
      testSize: 0.2,
      training: false,
      activeChart: 'roc',
      modelTrained: false,

      modelPerformance: {
        accuracy: 0.852,
        auc: 0.912,
        precision: 0.834,
        recall: 0.867,
        f1: 0.850,
        confusionMatrix: {
          tp: 68,
          fp: 13,
          fn: 10,
          tn: 65
        }
      },

      topFeatures: [
        { microorganism: 'Bacteroides', importance: 0.156, trend: 'increase' },
        { microorganism: 'Escherichia', importance: 0.134, trend: 'increase' },
        { microorganism: 'Lactobacillus', importance: 0.121, trend: 'decrease' },
        { microorganism: 'Bifidobacterium', importance: 0.098, trend: 'decrease' },
        { microorganism: 'Clostridium', importance: 0.087, trend: 'increase' }
      ],

      selectedFeatures: [
        { name: 'Bacteroides丰度', values: [50] },
        { name: 'Escherichia丰度', values: [45] },
        { name: 'Lactobacillus丰度', values: [60] },
        { name: 'Bifidobacterium丰度', values: [55] }
      ],

      predictionResult: {
        probability: 0.72,
        label: '高风险',
        confidence: 0.85,
        riskLevel: 'high-risk'
      },

      rocChart: null,
      importanceChart: null
    }
  },
  mounted() {
    this.initCharts()
  },
  methods: {
    initCharts() {
      this.rocChart = echarts.init(this.$refs.rocChart)
      this.importanceChart = echarts.init(this.$refs.importanceChart)
      this.updateCharts()
    },

    updateCharts() {
      // ROC曲线
      const rocOption = {
        title: {
          text: 'ROC曲线',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis'
        },
        legend: {
          data: ['模型ROC', '随机分类'],
          bottom: 10
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '15%',
          top: '10%',
          containLabel: true
        },
        xAxis: {
          type: 'value',
          name: '假阳性率',
          min: 0,
          max: 1
        },
        yAxis: {
          type: 'value',
          name: '真阳性率',
          min: 0,
          max: 1
        },
        series: [
          {
            name: '模型ROC',
            type: 'line',
            data: this.generateROCData(),
            smooth: true,
            lineStyle: {
              color: '#667eea',
              width: 3
            },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(102, 126, 234, 0.3)' },
                { offset: 1, color: 'rgba(102, 126, 234, 0.1)' }
              ])
            }
          },
          {
            name: '随机分类',
            type: 'line',
            data: [[0, 0], [1, 1]],
            lineStyle: {
              color: '#909399',
              type: 'dashed'
            }
          }
        ]
      }

      // 特征重要性
      const importanceOption = {
        title: {
          text: '特征重要性排序',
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
          name: '重要性'
        },
        yAxis: {
          type: 'category',
          data: this.topFeatures.map(f => f.microorganism).reverse(),
          axisLabel: {
            interval: 0
          }
        },
        series: [
          {
            name: '重要性',
            type: 'bar',
            data: this.topFeatures.map(f => ({
              value: f.importance,
              itemStyle: {
                color: f.trend === 'increase' ? '#f56c6c' : '#67c23a'
              }
            })).reverse(),
            label: {
              show: true,
              position: 'right',
              formatter: '{c}'
            }
          }
        ]
      }

      this.rocChart.setOption(rocOption)
      this.importanceChart.setOption(importanceOption)
    },

    generateROCData() {
      const data = []
      for (let i = 0; i <= 1; i += 0.01) {
        const tpr = 1 - Math.exp(-5 * i)  // 模拟ROC曲线
        data.push([i, tpr])
      }
      return data
    },

    async trainModel() {
      this.training = true

      // 模拟训练过程
      await new Promise(resolve => setTimeout(resolve, 2000))

      // 更新模型性能（随机微调）
      this.modelPerformance = {
        accuracy: 0.85 + Math.random() * 0.04,
        auc: 0.90 + Math.random() * 0.03,
        precision: 0.83 + Math.random() * 0.04,
        recall: 0.86 + Math.random() * 0.04,
        f1: 0.84 + Math.random() * 0.04,
        confusionMatrix: {
          tp: 65 + Math.floor(Math.random() * 10),
          fp: 12 + Math.floor(Math.random() * 5),
          fn: 11 + Math.floor(Math.random() * 5),
          tn: 62 + Math.floor(Math.random() * 10)
        }
      }

      this.modelTrained = true
      this.training = false
      this.updateCharts()
      this.$message.success('模型训练完成！')
    },

    makePrediction() {
      // 模拟预测
      const probability = 0.3 + Math.random() * 0.5
      this.predictionResult = {
        probability: probability,
        label: probability > 0.6 ? '高风险' : probability > 0.3 ? '中等风险' : '低风险',
        confidence: 0.8 + Math.random() * 0.15,
        riskLevel: probability > 0.6 ? 'high-risk' : probability > 0.3 ? 'medium-risk' : 'low-risk'
      }
    },

    getProgressColor(value) {
      if (value > 0.8) return '#67c23a'
      if (value > 0.6) return '#e6a23c'
      return '#f56c6c'
    }
  },
  beforeUnmount() {
    if (this.rocChart) this.rocChart.dispose()
    if (this.importanceChart) this.importanceChart.dispose()
  }
}
</script>

<style scoped>
.classification-analysis {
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

.model-controls {
  margin-bottom: 30px;
}

.performance-charts {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.model-performance, .top-features {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.model-performance h4, .top-features h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.metric-item {
  margin-bottom: 15px;
}

.metric-label {
  color: #6c757d;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.metric-value {
  color: #2c3e50;
  font-weight: 600;
  font-size: 1.1rem;
  margin-bottom: 5px;
}

.importance-value {
  font-weight: 600;
  color: #667eea;
}

.confusion-matrix {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.matrix-container {
  display: grid;
  grid-template-rows: auto 1fr 1fr;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  overflow: hidden;
}

.matrix-header, .matrix-row {
  display: grid;
  grid-template-columns: 100px 100px 100px;
}

.header-cell, .row-header, .matrix-cell {
  padding: 15px;
  text-align: center;
  border: 1px solid #e0e0e0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-cell {
  background: #f5f7fa;
  font-weight: 600;
}

.row-header {
  background: #f5f7fa;
  font-weight: 600;
}

.matrix-cell {
  font-weight: 600;
  font-size: 1.2rem;
}

.tp { background: #f0f9ff; color: #1890ff; }
.fp { background: #fff2f0; color: #ff4d4f; }
.fn { background: #fff7e6; color: #fa8c16; }
.tn { background: #f6ffed; color: #52c41a; }

.prediction-section {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-top: 20px;
}

.prediction-section h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.feature-input {
  margin-bottom: 20px;
}

.feature-label {
  display: block;
  margin-bottom: 8px;
  color: #6c757d;
  font-weight: 500;
}

.prediction-result {
  text-align: center;
}

.result-card {
  padding: 30px 20px;
  border-radius: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
}

.result-card.high-risk {
  background: linear-gradient(135deg, #f56c6c 0%, #e53e3e 100%);
}

.result-card.medium-risk {
  background: linear-gradient(135deg, #e6a23c 0%, #d69e2e 100%);
}

.result-card.low-risk {
  background: linear-gradient(135deg, #67c23a 0%, #38a169 100%);
}

.result-title {
  font-size: 1.1rem;
  margin-bottom: 10px;
  opacity: 0.9;
}

.result-probability {
  font-size: 2.5rem;
  font-weight: 700;
  margin-bottom: 5px;
}

.result-label {
  font-size: 1.3rem;
  font-weight: 600;
  margin-bottom: 10px;
}

.result-confidence {
  font-size: 0.9rem;
  opacity: 0.8;
}
</style>