<template>
  <div class="custom-analysis">
    <div class="analysis-header">
      <h2>自定义分析平台</h2>
      <p>上传自有数据并进行个性化分析</p>
    </div>

    <div class="analysis-steps">
      <el-steps :active="currentStep" align-center>
        <el-step title="数据上传" description="上传您的微生物数据"></el-step>
        <el-step title="数据预处理" description="清洗和标准化数据"></el-step>
        <el-step title="分析配置" description="选择分析方法"></el-step>
        <el-step title="执行分析" description="运行分析流程"></el-step>
        <el-step title="结果展示" description="查看分析结果"></el-step>
      </el-steps>
    </div>

    <div class="step-content">
      <!-- 步骤1: 数据上传 -->
      <div v-if="currentStep === 1" class="upload-step">
        <div class="upload-options">
          <div class="upload-card" @click="showTemplateDialog = true">
            <div class="upload-icon">
              <i class="el-icon-download"></i>
            </div>
            <h3>下载模板</h3>
            <p>获取标准数据格式模板</p>
          </div>

          <div class="upload-card" @click="$refs.fileInput.click()">
            <div class="upload-icon">
              <i class="el-icon-upload"></i>
            </div>
            <h3>上传数据</h3>
            <p>支持CSV、Excel格式</p>
            <input
                ref="fileInput"
                type="file"
                accept=".csv,.xlsx,.xls"
                @change="handleFileUpload"
                style="display: none"
            >
          </div>

          <div class="upload-card" @click="useSampleData">
            <div class="upload-icon">
              <i class="el-icon-data-analysis"></i>
            </div>
            <h3>使用示例数据</h3>
            <p>快速体验分析流程</p>
          </div>
        </div>

        <div v-if="uploadedFile" class="upload-preview">
          <h4>上传文件预览</h4>
          <div class="file-info">
            <el-tag type="success">{{ uploadedFile.name }}</el-tag>
            <span>大小: {{ (uploadedFile.size / 1024).toFixed(2) }} KB</span>
            <el-button size="small" @click="previewData">预览数据</el-button>
          </div>
        </div>
      </div>

      <!-- 步骤2: 数据预处理 -->
      <div v-if="currentStep === 2" class="preprocessing-step">
        <div class="preprocessing-options">
          <h4>数据预处理选项</h4>
          <el-form label-width="120px">
            <el-form-item label="缺失值处理">
              <el-radio-group v-model="preprocessing.missingValue">
                <el-radio label="remove">删除缺失行</el-radio>
                <el-radio label="mean">均值填充</el-radio>
                <el-radio label="median">中位数填充</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="数据标准化">
              <el-radio-group v-model="preprocessing.normalization">
                <el-radio label="none">不标准化</el-radio>
                <el-radio label="zscore">Z-score标准化</el-radio>
                <el-radio label="minmax">Min-Max归一化</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="异常值处理">
              <el-checkbox-group v-model="preprocessing.outlierMethods">
                <el-checkbox label="iqr">IQR方法</el-checkbox>
                <el-checkbox label="zscore">Z-score方法</el-checkbox>
              </el-checkbox-group>
            </el-form-item>

            <el-form-item label="数据过滤">
              <el-input-number
                  v-model="preprocessing.minAbundance"
                  :min="0"
                  :max="1"
                  :step="0.01"
                  placeholder="最小丰度阈值"
              ></el-input-number>
            </el-form-item>
          </el-form>
        </div>

        <div class="preview-section">
          <h4>数据预览</h4>
          <el-table :data="previewData" height="300" style="width: 100%">
            <el-table-column
                v-for="column in previewColumns"
                :key="column"
                :prop="column"
                :label="column"
                show-overflow-tooltip
            ></el-table-column>
          </el-table>
        </div>
      </div>

      <!-- 步骤3: 分析配置 -->
      <div v-if="currentStep === 3" class="config-step">
        <div class="analysis-methods">
          <h4>选择分析方法</h4>
          <el-checkbox-group v-model="selectedMethods">
            <div class="method-category">
              <h5>基础分析</h5>
              <el-checkbox label="diversity">α多样性分析</el-checkbox>
              <el-checkbox label="composition">群落组成分析</el-checkbox>
              <el-checkbox label="correlation">相关性分析</el-checkbox>
            </div>

            <div class="method-category">
              <h5>高级分析</h5>
              <el-checkbox label="differential">差异分析</el-checkbox>
              <el-checkbox label="enrichment">功能富集分析</el-checkbox>
              <el-checkbox label="network">网络分析</el-checkbox>
            </div>

            <div class="method-category">
              <h5>机器学习</h5>
              <el-checkbox label="classification">分类模型</el-checkbox>
              <el-checkbox label="clustering">聚类分析</el-checkbox>
              <el-checkbox label="prediction">预测模型</el-checkbox>
            </div>
          </el-checkbox-group>
        </div>

        <div class="advanced-settings">
          <h4>高级设置</h4>
          <el-collapse v-model="activeAdvancedSettings">
            <el-collapse-item title="统计参数" name="stats">
              <el-form label-width="100px">
                <el-form-item label="P值阈值">
                  <el-input-number
                      v-model="advancedSettings.pThreshold"
                      :min="0.001"
                      :max="0.1"
                      :step="0.001"
                  ></el-input-number>
                </el-form-item>
                <el-form-item label="FDR校正">
                  <el-switch v-model="advancedSettings.fdrCorrection"></el-switch>
                </el-form-item>
              </el-form>
            </el-collapse-item>

            <el-collapse-item title="可视化设置" name="visualization">
              <el-form label-width="100px">
                <el-form-item label="图表主题">
                  <el-select v-model="advancedSettings.chartTheme">
                    <el-option label="默认" value="default"></el-option>
                    <el-option label="科学" value="scientific"></el-option>
                    <el-option label="暗色" value="dark"></el-option>
                  </el-select>
                </el-form-item>
                <el-form-item label="输出格式">
                  <el-select v-model="advancedSettings.outputFormat">
                    <el-option label="PNG" value="png"></el-option>
                    <el-option label="PDF" value="pdf"></el-option>
                    <el-option label="SVG" value="svg"></el-option>
                  </el-select>
                </el-form-item>
              </el-form>
            </el-collapse-item>
          </el-collapse>
        </div>
      </div>

      <!-- 步骤4: 执行分析 -->
      <div v-if="currentStep === 4" class="execution-step">
        <div class="progress-section">
          <h4>分析进度</h4>
          <el-progress
              :percentage="analysisProgress"
              :status="analysisStatus"
              :stroke-width="10"
          ></el-progress>

          <div class="progress-logs">
            <div
                v-for="(log, index) in progressLogs"
                :key="index"
                class="log-item"
                :class="log.type"
            >
              <i :class="getLogIcon(log.type)"></i>
              {{ log.message }}
            </div>
          </div>
        </div>

        <div class="execution-controls">
          <el-button
              type="primary"
              @click="startAnalysis"
              :loading="analysisRunning"
              :disabled="analysisRunning"
          >
            <i class="el-icon-video-play"></i>
            {{ analysisRunning ? '分析中...' : '开始分析' }}
          </el-button>

          <el-button
              @click="pauseAnalysis"
              :disabled="!analysisRunning"
          >
            <i class="el-icon-video-pause"></i>
            暂停
          </el-button>
        </div>
      </div>

      <!-- 步骤5: 结果展示 -->
      <div v-if="currentStep === 5" class="results-step">
        <div class="results-overview">
          <h4>分析结果概览</h4>
          <el-row :gutter="20">
            <el-col :span="6" v-for="result in analysisResults" :key="result.id">
              <div class="result-card" @click="viewResultDetail(result.id)">
                <div class="result-icon" :style="{ background: result.color }">
                  <i :class="result.icon"></i>
                </div>
                <div class="result-info">
                  <div class="result-title">{{ result.title }}</div>
                  <div class="result-status" :class="result.status">
                    {{ result.status === 'completed' ? '已完成' : '进行中' }}
                  </div>
                </div>
              </div>
            </el-col>
          </el-row>
        </div>

        <div class="results-actions">
          <el-button-group>
            <el-button type="primary" @click="exportAllResults">
              <i class="el-icon-download"></i>
              导出所有结果
            </el-button>
            <el-button @click="generateReport">
              <i class="el-icon-document"></i>
              生成报告
            </el-button>
            <el-button @click="restartAnalysis">
              <i class="el-icon-refresh"></i>
              重新分析
            </el-button>
          </el-button-group>
        </div>
      </div>
    </div>

    <div class="step-actions">
      <el-button @click="previousStep" :disabled="currentStep === 1">
        <i class="el-icon-arrow-left"></i>
        上一步
      </el-button>

      <el-button
          type="primary"
          @click="nextStep"
          :disabled="!canProceed"
          :loading="stepLoading"
      >
        {{ currentStep === 5 ? '完成' : '下一步' }}
        <i class="el-icon-arrow-right"></i>
      </el-button>
    </div>

    <!-- 模板下载对话框 -->
    <el-dialog
        title="下载数据模板"
        v-model="showTemplateDialog"
        width="500px"
    >
      <div class="template-options">
        <div class="template-item" @click="downloadTemplate('basic')">
          <i class="el-icon-document"></i>
          <div>
            <h4>基础模板</h4>
            <p>包含基本微生物丰度数据</p>
          </div>
        </div>

        <div class="template-item" @click="downloadTemplate('advanced')">
          <i class="el-icon-collection"></i>
          <div>
            <h4>高级模板</h4>
            <p>包含元数据和临床信息</p>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
export default {
  name: 'CustomAnalysis',
  data() {
    return {
      currentStep: 1,
      stepLoading: false,
      showTemplateDialog: false,
      uploadedFile: null,
      uploadedData: [],
      previewColumns: [],
      preprocessing: {
        missingValue: 'remove',
        normalization: 'zscore',
        outlierMethods: ['iqr'],
        minAbundance: 0.001
      },
      selectedMethods: ['diversity', 'composition'],
      advancedSettings: {
        pThreshold: 0.05,
        fdrCorrection: true,
        chartTheme: 'default',
        outputFormat: 'png'
      },
      activeAdvancedSettings: ['stats'],
      analysisProgress: 0,
      analysisStatus: 'success',
      analysisRunning: false,
      progressLogs: [],
      analysisResults: [
        {
          id: 'diversity',
          title: '多样性分析',
          status: 'completed',
          icon: 'el-icon-pie-chart',
          color: '#667eea'
        },
        {
          id: 'composition',
          title: '组成分析',
          status: 'completed',
          icon: 'el-icon-data-board',
          color: '#f56c6c'
        }
      ],
      analysisInterval: null
    }
  },
  computed: {
    canProceed() {
      switch (this.currentStep) {
        case 1:
          return this.uploadedFile !== null
        case 2:
          return this.uploadedData.length > 0
        case 3:
          return this.selectedMethods.length > 0
        case 4:
          return this.analysisProgress === 100
        default:
          return true
      }
    },
    previewData() {
      return this.uploadedData.slice(0, 10)
    },
    previewColumns() {
      return this.uploadedData.length > 0 ? Object.keys(this.uploadedData[0]) : []
    }
  },
  methods: {
    // 步骤导航
    nextStep() {
      if (this.currentStep < 5) {
        this.stepLoading = true
        setTimeout(() => {
          this.currentStep++
          this.stepLoading = false
        }, 500)
      } else {
        this.completeAnalysis()
      }
    },

    previousStep() {
      if (this.currentStep > 1) {
        this.currentStep--
      }
    },

    // 文件上传处理
    handleFileUpload(event) {
      const file = event.target.files[0]
      if (file) {
        this.uploadedFile = file
        this.parseUploadedFile(file)
      }
    },

    parseUploadedFile(file) {
      // 模拟文件解析
      this.stepLoading = true
      setTimeout(() => {
        // 生成模拟数据
        this.uploadedData = this.generateSampleData()
        this.stepLoading = false
        this.$message.success('文件解析成功！')
      }, 1000)
    },

    generateSampleData() {
      const sampleData = []
      const microbes = ['Bacteroides', 'Escherichia', 'Lactobacillus', 'Bifidobacterium', 'Clostridium']

      for (let i = 0; i < 20; i++) {
        sampleData.push({
          microorganism: microbes[Math.floor(Math.random() * microbes.length)],
          abundance: (Math.random() * 100).toFixed(2),
          relative_abundance: (Math.random()).toFixed(4),
          group: Math.random() > 0.5 ? 'AD' : 'Control',
          sample_id: `Sample_${i + 1}`,
          clinical_score: (Math.random() * 30 + 10).toFixed(1)
        })
      }
      return sampleData
    },

    useSampleData() {
      this.uploadedData = this.generateSampleData()
      this.uploadedFile = {name: '示例数据.csv', size: 2048}
      this.$message.success('已加载示例数据！')
    },

    previewData() {
      this.$message.info('数据预览功能')
    },

    // 模板下载
    downloadTemplate(type) {
      const templateContent = type === 'basic'
          ? this.generateBasicTemplate()
          : this.generateAdvancedTemplate()

      const blob = new Blob([templateContent], {type: 'text/csv;charset=utf-8;'})
      const link = document.createElement('a')
      const url = URL.createObjectURL(blob)

      link.setAttribute('href', url)
      link.setAttribute('download', `microbiome_template_${type}.csv`)
      link.style.visibility = 'hidden'

      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)

      this.showTemplateDialog = false
      this.$message.success('模板下载成功！')
    },

    generateBasicTemplate() {
      return `microorganism,abundance,relative_abundance,group,sample_id
Bacteroides,45.2,0.125,AD,Sample_001
Escherichia,23.1,0.064,Control,Sample_002
Lactobacillus,67.8,0.188,AD,Sample_003
Bifidobacterium,34.5,0.096,Control,Sample_004
Clostridium,28.9,0.080,AD,Sample_005`
    },

    generateAdvancedTemplate() {
      return `microorganism,abundance,relative_abundance,group,sample_id,age,gender,bmi,mmse_score,apoe_status
Bacteroides,45.2,0.125,AD,Sample_001,72,M,24.5,18,ε4/ε4
Escherichia,23.1,0.064,Control,Sample_002,68,F,26.1,29,ε3/ε3
Lactobacillus,67.8,0.188,AD,Sample_003,75,M,23.8,16,ε4/ε3
Bifidobacterium,34.5,0.096,Control,Sample_004,70,F,25.2,28,ε3/ε3
Clostridium,28.9,0.080,AD,Sample_005,78,M,22.9,14,ε4/ε4`
    },

    // 分析执行
    startAnalysis() {
      this.analysisRunning = true
      this.analysisProgress = 0
      this.progressLogs = []

      this.addProgressLog('info', '开始数据分析流程...')

      this.analysisInterval = setInterval(() => {
        this.analysisProgress += 5

        // 模拟分析进度日志
        if (this.analysisProgress === 10) {
          this.addProgressLog('info', '数据预处理完成')
        } else if (this.analysisProgress === 30) {
          this.addProgressLog('info', '执行多样性分析...')
        } else if (this.analysisProgress === 50) {
          this.addProgressLog('info', '执行群落组成分析...')
        } else if (this.analysisProgress === 70) {
          this.addProgressLog('info', '执行差异分析...')
        } else if (this.analysisProgress === 90) {
          this.addProgressLog('success', '分析完成，生成结果中...')
        } else if (this.analysisProgress === 100) {
          this.addProgressLog('success', '所有分析完成！')
          this.analysisRunning = false
          clearInterval(this.analysisInterval)
          this.generateResults()
        }
      }, 500)
    },

    pauseAnalysis() {
      if (this.analysisInterval) {
        clearInterval(this.analysisInterval)
        this.analysisRunning = false
        this.addProgressLog('warning', '分析已暂停')
      }
    },

    addProgressLog(type, message) {
      this.progressLogs.unshift({
        type,
        message,
        timestamp: new Date().toLocaleTimeString()
      })

      // 限制日志数量
      if (this.progressLogs.length > 20) {
        this.progressLogs = this.progressLogs.slice(0, 20)
      }
    },

    getLogIcon(type) {
      const icons = {
        info: 'el-icon-info',
        success: 'el-icon-success',
        warning: 'el-icon-warning',
        error: 'el-icon-error'
      }
      return icons[type] || 'el-icon-info'
    },

    generateResults() {
      // 根据选择的方法生成结果
      this.analysisResults = this.selectedMethods.map(method => {
        const methodConfig = {
          diversity: {title: '多样性分析', icon: 'el-icon-pie-chart', color: '#667eea'},
          composition: {title: '群落组成分析', icon: 'el-icon-data-board', color: '#f56c6c'},
          correlation: {title: '相关性分析', icon: 'el-icon-connection', color: '#e6a23c'},
          differential: {title: '差异分析', icon: 'el-icon-trend-charts', color: '#67c23a'},
          enrichment: {title: '功能富集分析', icon: 'el-icon-cpu', color: '#909399'},
          network: {title: '网络分析', icon: 'el-icon-link', color: '#ff85c0'},
          classification: {title: '分类模型', icon: 'el-icon-c-scale-to-original', color: '#36cfc9'},
          clustering: {title: '聚类分析', icon: 'el-icon-star-off', color: '#597ef7'},
          prediction: {title: '预测模型', icon: 'el-icon-odometer', color: '#9254de'}
        }

        return {
          id: method,
          status: 'completed',
          ...methodConfig[method]
        }
      })
    },

    // 结果查看和导出
    viewResultDetail(resultId) {
      this.$message.info(`查看 ${resultId} 的详细结果`)
      // 这里可以打开详细结果对话框或跳转到结果页面
    },

    exportAllResults() {
      const resultsData = {
        analysisConfig: {
          methods: this.selectedMethods,
          preprocessing: this.preprocessing,
          advancedSettings: this.advancedSettings
        },
        results: this.analysisResults,
        dataSummary: {
          totalSamples: this.uploadedData.length,
          totalMicrobes: new Set(this.uploadedData.map(d => d.microorganism)).size,
          analysisDate: new Date().toISOString()
        }
      }

      const dataStr = JSON.stringify(resultsData, null, 2)
      const dataUri = 'data:application/json;charset=utf-8,' + encodeURIComponent(dataStr)

      const linkElement = document.createElement('a')
      linkElement.setAttribute('href', dataUri)
      linkElement.setAttribute('download', 'analysis_results.json')
      linkElement.click()

      this.$message.success('结果导出成功！')
    },

    generateReport() {
      this.$message.info('正在生成分析报告...')
      // 模拟报告生成
      setTimeout(() => {
        this.$message.success('分析报告生成完成！')
      }, 2000)
    },

    restartAnalysis() {
      this.$confirm('确定要重新开始分析吗？当前进度将丢失。', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        this.currentStep = 1
        this.uploadedFile = null
        this.uploadedData = []
        this.selectedMethods = ['diversity', 'composition']
        this.analysisProgress = 0
        this.progressLogs = []
        this.$message.success('已重置分析流程')
      })
    },

    completeAnalysis() {
      this.$message.success('分析流程完成！')
      // 这里可以跳转到结果页面或关闭对话框
    }
  },
  beforeUnmount() {
    if (this.analysisInterval) {
      clearInterval(this.analysisInterval)
    }
  }
}
</script>

<style scoped>
.custom-analysis {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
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
  font-size: 1.1rem;
}

.analysis-steps {
  margin-bottom: 40px;
}

.step-content {
  min-height: 400px;
  margin-bottom: 30px;
}

/* 上传步骤样式 */
.upload-options {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.upload-card {
  background: white;
  padding: 30px 20px;
  border-radius: 12px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px dashed #e9ecef;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.upload-card:hover {
  transform: translateY(-4px);
  border-color: #667eea;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.upload-icon {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.8rem;
  margin: 0 auto 15px;
}

.upload-card h3 {
  color: #2c3e50;
  margin-bottom: 8px;
}

.upload-card p {
  color: #6c757d;
  margin: 0;
}

.upload-preview {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.upload-preview h4 {
  color: #2c3e50;
  margin-bottom: 15px;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 15px;
  flex-wrap: wrap;
}

/* 预处理步骤样式 */
.preprocessing-options {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.preprocessing-options h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.preview-section {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.preview-section h4 {
  color: #2c3e50;
  margin-bottom: 15px;
}

/* 配置步骤样式 */
.analysis-methods {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.analysis-methods h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.method-category {
  margin-bottom: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 6px;
}

.method-category h5 {
  color: #495057;
  margin-bottom: 10px;
  font-weight: 600;
}

.advanced-settings {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.advanced-settings h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

/* 执行步骤样式 */
.execution-step {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.progress-section h4 {
  color: #2c3e50;
  margin-bottom: 20px;
}

.progress-logs {
  margin-top: 20px;
  max-height: 200px;
  overflow-y: auto;
  border: 1px solid #e9ecef;
  border-radius: 6px;
  padding: 10px;
}

.log-item {
  padding: 8px 12px;
  border-radius: 4px;
  margin-bottom: 5px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.log-item.info {
  background: #e6f7ff;
  color: #1890ff;
}

.log-item.success {
  background: #f6ffed;
  color: #52c41a;
}

.log-item.warning {
  background: #fffbe6;
  color: #faad14;
}

.log-item.error {
  background: #fff2f0;
  color: #ff4d4f;
}

.execution-controls {
  margin-top: 30px;
  text-align: center;
}

/* 结果步骤样式 */
.results-overview {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.results-overview h4 {
  color: #2c3e50;
  margin-bottom: 20px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 10px;
}

.result-card {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 15px;
  border-left: 4px solid #667eea;
}

.result-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.result-icon {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.5rem;
}

.result-info {
  flex: 1;
}

.result-title {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.result-status {
  font-size: 0.85rem;
  font-weight: 500;
}

.result-status.completed {
  color: #67c23a;
}

.result-status.running {
  color: #e6a23c;
}

.results-actions {
  text-align: center;
}

/* 模板下载样式 */
.template-options {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.template-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  border: 1px solid #e9ecef;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.template-item:hover {
  border-color: #667eea;
  background: #f8f9fa;
}

.template-item i {
  font-size: 2rem;
  color: #667eea;
}

.template-item h4 {
  color: #2c3e50;
  margin-bottom: 5px;
}

.template-item p {
  color: #6c757d;
  margin: 0;
}

/* 步骤操作按钮 */
.step-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 20px;
  border-top: 1px solid #e9ecef;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .upload-options {
    grid-template-columns: 1fr;
  }

  .step-actions {
    flex-direction: column;
    gap: 10px;
  }

  .step-actions .el-button {
    width: 100%;
  }
}
</style>