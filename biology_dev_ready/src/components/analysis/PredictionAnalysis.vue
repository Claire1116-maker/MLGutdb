<template>
  <div class="prediction-analysis">
    <div class="analysis-header">
      <h3>AD风险预测模型</h3>
      <p>基于肠道微生物特征的阿尔茨海默病风险量化评估</p>
    </div>

    <div class="prediction-controls">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-select v-model="predictionModel" placeholder="预测模型" style="width: 100%">
            <el-option label="随机森林回归" value="rf_regression"></el-option>
            <el-option label="XGBoost回归" value="xgboost"></el-option>
            <el-option label="梯度提升回归" value="gbm"></el-option>
            <el-option label="支持向量回归" value="svr"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="targetVariable" placeholder="预测目标" style="width: 100%">
            <el-option label="MMSE评分" value="mmse"></el-option>
            <el-option label="认知下降率" value="cognitive_decline"></el-option>
            <el-option label="疾病风险评分" value="risk_score"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-input-number
              v-model="predictionHorizon"
              :min="1"
              :max="5"
              :step="1"
              label="预测年限"
              style="width: 100%"
          ></el-input-number>
        </el-col>
        <el-col :span="6">
          <el-button type="primary" @click="trainPredictionModel" style="width: 100%" :loading="training">
            <i class="mdi mdi-chart-line"></i>
            {{ training ? '训练中...' : '训练模型' }}
          </el-button>
        </el-col>
      </el-row>
    </div>

    <div class="analysis-content">
      <el-row :gutter="20">
        <el-col :span="16">
          <div class="prediction-visualization">
            <el-tabs v-model="activePredictionTab">
              <el-tab-pane label="预测性能" name="performance">
                <div class="performance-grid">
                  <div class="performance-chart">
                    <div ref="predictionChart" style="height: 350px;"></div>
                  </div>
                  <div class="residual-analysis">
                    <div ref="residualChart" style="height: 350px;"></div>
                  </div>
                </div>
              </el-tab-pane>
              <el-tab-pane label="SHAP分析" name="shap">
                <div ref="shapChart" style="height: 400px;"></div>
              </el-tab-pane>
              <el-tab-pane label="部分依赖图" name="pdp">
                <div ref="pdpChart" style="height: 400px;"></div>
              </el-tab-pane>
            </el-tabs>
          </div>
        </el-col>

        <el-col :span="8">
          <div class="model-evaluation">
            <h4>模型评估指标</h4>
            <div class="evaluation-metrics">
              <div class="evaluation-item">
                <div class="eval-icon r2">
                  <i class="mdi mdi-chart-donut"></i>
                </div>
                <div class="eval-info">
                  <div class="eval-value">{{ modelPerformance.r2.toFixed(3) }}</div>
                  <div class="eval-label">R² 决定系数</div>
                  <div class="eval-description">解释方差比例</div>
                </div>
              </div>

              <div class="evaluation-item">
                <div class="eval-icon mae">
                  <i class="mdi mdi-chart-box"></i>
                </div>
                <div class="eval-info">
                  <div class="eval-value">{{ modelPerformance.mae.toFixed(2) }}</div>
                  <div class="eval-label">平均绝对误差</div>
                  <div class="eval-description">预测误差</div>
                </div>
              </div>

              <div class="evaluation-item">
                <div class="eval-icon rmse">
                  <i class="mdi mdi-chart-bell-curve"></i>
                </div>
                <div class="eval-info">
                  <div class="eval-value">{{ modelPerformance.rmse.toFixed(2) }}</div>
                  <div class="eval-label">均方根误差</div>
                  <div class="eval-description">误差标准差</div>
                </div>
              </div>

              <div class="evaluation-item">
                <div class="eval-icon mape">
                  <i class="mdi mdi-percent"></i>
                </div>
                <div class="eval-info">
                  <div class="eval-value">{{ (modelPerformance.mape * 100).toFixed(1) }}%</div>
                  <div class="eval-label">平均绝对百分比误差</div>
                  <div class="eval-description">相对误差</div>
                </div>
              </div>
            </div>
          </div>

          <div class="feature-importance">
            <h4>特征重要性</h4>
            <el-table :data="featureImportance" height="250" style="width: 100%">
              <el-table-column prop="feature" label="特征" width="120"></el-table-column>
              <el-table-column prop="importance" label="重要性" width="80">
                <template #default="scope">
                  <span class="importance-value">{{ scope.row.importance.toFixed(3) }}</span>
                </template>
              </el-table-column>
              <el-table-column label="影响方向" width="80">
                <template #default="scope">
                  <i :class="scope.row.direction === 'positive' ? 'mdi mdi-arrow-up' : 'mdi mdi-arrow-down'"
                     :style="{ color: scope.row.direction === 'positive' ? '#f56c6c' : '#67c23a' }"></i>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-col>
      </el-row>

      <!-- 个性化预测 -->
      <div class="personalized-prediction">
        <h4>个性化风险预测</h4>
        <el-row :gutter="20">
          <el-col :span="16">
            <div class="patient-profile">
              <el-form :model="patientData" label-width="120px">
                <el-row :gutter="20">
                  <el-col :span="8">
                    <el-form-item label="年龄">
                      <el-input-number
                          v-model="patientData.age"
                          :min="50"
                          :max="90"
                          :step="1"
                          style="width: 100%"
                      ></el-input-number>
                    </el-form-item>
                  </el-col>
                  <el-col :span="8">
                    <el-form-item label="性别">
                      <el-radio-group v-model="patientData.gender">
                        <el-radio label="male">男性</el-radio>
                        <el-radio label="female">女性</el-radio>
                      </el-radio-group>
                    </el-form-item>
                  </el-col>
                  <el-col :span="8">
                    <el-form-item label="当前MMSE">
                      <el-input-number
                          v-model="patientData.currentMMSE"
                          :min="0"
                          :max="30"
                          :step="1"
                          style="width: 100%"
                      ></el-input-number>
                    </el-form-item>
                  </el-col>
                </el-row>

                <div class="microbial-inputs">
                  <h5>微生物丰度输入</h5>
                  <el-row :gutter="10">
                    <el-col v-for="microbe in microbialFeatures" :key="microbe.name" :span="6">
                      <el-form-item :label="microbe.name">
                        <el-slider
                            v-model="microbe.value"
                            :min="0"
                            :max="100"
                            :step="1"
                            show-input
                        ></el-slider>
                      </el-form-item>
                    </el-col>
                  </el-row>
                </div>
              </el-form>
            </div>
          </el-col>

          <el-col :span="8">
            <div class="prediction-output">
              <div class="risk-assessment">
                <div class="risk-score">
                  <div class="score-value">{{ predictionResult.riskScore.toFixed(1) }}</div>
                  <div class="score-label">风险评分</div>
                </div>
                <div class="risk-category">
                  <div class="category-badge" :class="predictionResult.riskCategory">
                    {{ predictionResult.riskLevel }}
                  </div>
                  <div class="category-description">
                    {{ predictionResult.description }}
                  </div>
                </div>
              </div>

              <div class="prediction-details">
                <div class="detail-item">
                  <span class="detail-label">预测MMSE变化:</span>
                  <span class="detail-value" :class="predictionResult.mmseChange >= 0 ? 'positive' : 'negative'">
                    {{ predictionResult.mmseChange >= 0 ? '+' : '' }}{{ predictionResult.mmseChange.toFixed(1) }}
                  </span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">置信区间:</span>
                  <span class="detail-value">
                    [{{ predictionResult.confidenceInterval[0].toFixed(1) }}, {{ predictionResult.confidenceInterval[1].toFixed(1) }}]
                  </span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">预测可靠性:</span>
                  <span class="detail-value">{{ (predictionResult.reliability * 100).toFixed(1) }}%</span>
                </div>
              </div>

              <el-button
                  type="primary"
                  @click="makePersonalizedPrediction"
                  style="width: 100%; margin-top: 20px;"
                  :disabled="!modelTrained"
              >
                <i class="mdi mdi-calculator"></i>
                计算风险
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
  name: 'PredictionAnalysis',
  data() {
    return {
      predictionModel: 'rf_regression',
      targetVariable: 'mmse',
      predictionHorizon: 2,
      training: false,
      activePredictionTab: 'performance',
      modelTrained: false,

      modelPerformance: {
        r2: 0.763,
        mae: 1.24,
        rmse: 1.58,
        mape: 0.086
      },

      featureImportance: [
        { feature: 'Bacteroides', importance: 0.184, direction: 'positive' },
        { feature: 'Escherichia', importance: 0.156, direction: 'positive' },
        { feature: 'Lactobacillus', importance: 0.132, direction: 'negative' },
        { feature: 'Bifidobacterium', importance: 0.115, direction: 'negative' },
        { feature: 'Clostridium', importance: 0.098, direction: 'positive' }
      ],

      patientData: {
        age: 65,
        gender: 'male',
        currentMMSE: 26
      },

      microbialFeatures: [
        { name: 'Bacteroides', value: 50 },
        { name: 'Escherichia', value: 45 },
        { name: 'Lactobacillus', value: 60 },
        { name: 'Bifidobacterium', value: 55 }
      ],

      predictionResult: {
        riskScore: 72.5,
        riskCategory: 'medium-risk',
        riskLevel: '中等风险',
        description: '建议定期监测和生活方式干预',
        mmseChange: -2.3,
        confidenceInterval: [70.1, 74.9],
        reliability: 0.82
      },

      predictionChart: null,
      residualChart: null,
      shapChart: null,
      pdpChart: null
    }
  },
  mounted() {
    this.initCharts()
    this.trainPredictionModel()
  },
  methods: {
    initCharts() {
      this.predictionChart = echarts.init(this.$refs.predictionChart)
      this.residualChart = echarts.init(this.$refs.residualChart)
      this.shapChart = echarts.init(this.$refs.shapChart)
      this.pdpChart = echarts.init(this.$refs.pdpChart)
    },

    async trainPredictionModel() {
      this.training = true

      // 模拟模型训练
      await new Promise(resolve => setTimeout(resolve, 2000))

      // 更新模型性能
      this.modelPerformance = {
        r2: 0.75 + Math.random() * 0.05,
        mae: 1.2 + Math.random() * 0.3,
        rmse: 1.5 + Math.random() * 0.4,
        mape: 0.08 + Math.random() * 0.02
      }

      this.modelTrained = true
      this.training = false
      this.updateCharts()
      this.$message.success('预测模型训练完成！')
    },

    updateCharts() {
      this.updatePredictionChart()
      this.updateResidualChart()
      this.updateShapChart()
      this.updatePDPChart()
    },

    updatePredictionChart() {
      // 预测 vs 实际值图表
      const actualData = []
      const predictedData = []

      for (let i = 0; i < 50; i++) {
        const actual = 20 + Math.random() * 10
        actualData.push(actual)
        predictedData.push(actual + (Math.random() - 0.5) * 2)
      }

      const option = {
        title: {
          text: '预测 vs 实际值',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis'
        },
        legend: {
          data: ['实际值', '预测值'],
          top: '10%'
        },
        xAxis: {
          type: 'category',
          data: Array.from({length: 50}, (_, i) => `样本${i + 1}`)
        },
        yAxis: {
          type: 'value',
          name: 'MMSE评分'
        },
        series: [
          {
            name: '实际值',
            type: 'scatter',
            data: actualData,
            symbolSize: 6,
            itemStyle: {
              color: '#667eea'
            }
          },
          {
            name: '预测值',
            type: 'scatter',
            data: predictedData,
            symbolSize: 6,
            itemStyle: {
              color: '#f56c6c'
            }
          }
        ]
      }

      this.predictionChart.setOption(option)
    },

    updateResidualChart() {
      // 残差分析图
      const residuals = Array.from({length: 50}, () => (Math.random() - 0.5) * 4)

      const option = {
        title: {
          text: '残差分析',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis'
        },
        xAxis: {
          type: 'value',
          name: '预测值'
        },
        yAxis: {
          type: 'value',
          name: '残差'
        },
        series: [{
          type: 'scatter',
          data: Array.from({length: 50}, (_, i) => [25 + Math.random() * 5, residuals[i]]),
          symbolSize: 6,
          itemStyle: {
            color: '#4ecdc4'
          }
        }]
      }

      this.residualChart.setOption(option)
    },

    updateShapChart() {
      // SHAP特征重要性
      const option = {
        title: {
          text: 'SHAP特征重要性',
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
          name: 'SHAP值'
        },
        yAxis: {
          type: 'category',
          data: this.featureImportance.map(f => f.feature).reverse(),
          axisLabel: {
            interval: 0
          }
        },
        series: [{
          name: 'SHAP值',
          type: 'bar',
          data: this.featureImportance.map(f => ({
            value: f.importance,
            itemStyle: {
              color: f.direction === 'positive' ? '#f56c6c' : '#67c23a'
            }
          })).reverse(),
          label: {
            show: true,
            position: 'right',
            formatter: '{c}'
          }
        }]
      }

      this.shapChart.setOption(option)
    },

    updatePDPChart() {
      // 部分依赖图
      const option = {
        title: {
          text: 'Bacteroides部分依赖图',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis'
        },
        xAxis: {
          type: 'value',
          name: 'Bacteroides丰度'
        },
        yAxis: {
          type: 'value',
          name: '对预测的影响'
        },
        series: [{
          type: 'line',
          data: Array.from({length: 20}, (_, i) => [i * 5, Math.sin(i * 0.5) * 2]),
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
        }]
      }

      this.pdpChart.setOption(option)
    },

    makePersonalizedPrediction() {
      // 模拟个性化预测
      const baseScore = 50
      const ageEffect = (this.patientData.age - 65) * 0.5
      const genderEffect = this.patientData.gender === 'male' ? 5 : 0
      const mmseEffect = (this.patientData.currentMMSE - 25) * -2

      const microbialEffect = this.microbialFeatures.reduce((sum, microbe) => {
        return sum + (microbe.value - 50) * 0.1
      }, 0)

      const riskScore = baseScore + ageEffect + genderEffect + mmseEffect + microbialEffect + (Math.random() - 0.5) * 10

      let riskCategory, riskLevel, description
      if (riskScore > 80) {
        riskCategory = 'high-risk'
        riskLevel = '高风险'
        description = '强烈建议医疗干预和密切监测'
      } else if (riskScore > 60) {
        riskCategory = 'medium-risk'
        riskLevel = '中等风险'
        description = '建议定期监测和生活方式干预'
      } else {
        riskCategory = 'low-risk'
        riskLevel = '低风险'
        description = '继续保持健康生活方式'
      }

      this.predictionResult = {
        riskScore: Math.max(0, Math.min(100, riskScore)),
        riskCategory,
        riskLevel,
        description,
        mmseChange: - (riskScore / 100) * 4,
        confidenceInterval: [riskScore - 2.5, riskScore + 2.5],
        reliability: 0.8 + Math.random() * 0.15
      }

      this.$message.success('风险评估完成！')
    }
  },
  beforeUnmount() {
    [this.predictionChart, this.residualChart, this.shapChart, this.pdpChart].forEach(chart => {
      if (chart) chart.dispose()
    })
  }
}
</script>

<style scoped>
.prediction-analysis {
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

.prediction-controls {
  margin-bottom: 30px;
}

.prediction-visualization {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.performance-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.performance-chart, .residual-analysis {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
}

.model-evaluation {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.model-evaluation h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.evaluation-metrics {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.evaluation-item {
  display: flex;
  align-items: center;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.eval-icon {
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

.eval-icon.r2 {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.eval-icon.mae {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.eval-icon.rmse {
  background: linear-gradient(135deg, #4ecdc4, #44a08d);
}

.eval-icon.mape {
  background: linear-gradient(135deg, #ff6b6b, #ee5a52);
}

.eval-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.eval-label {
  color: #6c757d;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.eval-description {
  color: #28a745;
  font-size: 0.8rem;
  font-weight: 500;
}

.feature-importance {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.feature-importance h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.importance-value {
  font-weight: 600;
  color: #667eea;
}

.personalized-prediction {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-top: 20px;
}

.personalized-prediction h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.patient-profile {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
}

.microbial-inputs {
  margin-top: 20px;
}

.microbial-inputs h5 {
  color: #2c3e50;
  margin-bottom: 15px;
  border-bottom: 1px solid #dee2e6;
  padding-bottom: 8px;
}

.prediction-output {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  height: 100%;
}

.risk-assessment {
  text-align: center;
  margin-bottom: 20px;
}

.risk-score {
  margin-bottom: 15px;
}

.score-value {
  font-size: 3rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.score-label {
  color: #6c757d;
  font-size: 1rem;
}

.risk-category {
  margin-bottom: 20px;
}

.category-badge {
  display: inline-block;
  padding: 8px 16px;
  border-radius: 20px;
  color: white;
  font-weight: 600;
  margin-bottom: 10px;
}

.category-badge.high-risk {
  background: linear-gradient(135deg, #f56c6c, #e53e3e);
}

.category-badge.medium-risk {
  background: linear-gradient(135deg, #e6a23c, #d69e2e);
}

.category-badge.low-risk {
  background: linear-gradient(135deg, #67c23a, #38a169);
}

.category-description {
  color: #6c757d;
  font-size: 0.9rem;
}

.prediction-details {
  background: white;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-label {
  color: #6c757d;
  font-size: 0.9rem;
}

.detail-value {
  font-weight: 600;
  color: #2c3e50;
}

.detail-value.positive {
  color: #67c23a;
}

.detail-value.negative {
  color: #f56c6c;
}
</style>