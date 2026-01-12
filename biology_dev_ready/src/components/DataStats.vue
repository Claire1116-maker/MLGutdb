<template>
  <div class="modern-stats">
    <div class="container">
      <el-row :gutter="30">
        <el-col v-for="stat in stats" :key="stat.id" :xs="12" :sm="8" :md="stat.col">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-content">
              <div class="stat-icon" :style="{ background: stat.color }">
                <i :class="stat.icon"></i>
              </div>
              <div class="stat-info">
                <div class="stat-number">{{ stat.value }}</div>
                <div class="stat-label">{{ stat.label }}</div>
                <div class="stat-desc" v-if="stat.description">{{ stat.description }}</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script>
import { microorganismsApi } from '@/api/microorganisms'

export default {
  name: 'DataStats',
  data() {
    return {
      stats: [
        {
          id: 1,
          value: '0',
          label: '微生物记录',
          description: '肠道微生物数据',
          icon: 'mdi mdi-bacteria',
          color: 'linear-gradient(135deg, #4facfe, #00f2fe)',
          col: 4
        },
        {
          id: 2,
          value: '0',
          label: '显著相关',
          description: '与AD显著相关',
          icon: 'mdi mdi-chart-line',
          color: 'linear-gradient(135deg, #43e97b, #38f9d7)',
          col: 4
        },
        {
          id: 3,
          value: '0',
          label: '代谢通路',
          description: '主要代谢机制',
          icon: 'mdi mdi-chart-bell-curve',
          color: 'linear-gradient(135deg, #fa709a, #fee140)',
          col: 4
        },
        {
          id: 4,
          value: '0',
          label: '实验支持',
          description: '有实验证据',
          icon: 'mdi mdi-flask',
          color: 'linear-gradient(135deg, #a8edea, #fed6e3)',
          col: 6
        },
        {
          id: 5,
          value: '0',
          label: '高评分',
          description: '相关性评分≥80',
          icon: 'mdi mdi-star',
          color: 'linear-gradient(135deg, #d299c2, #fef9d7)',
          col: 6
        }
      ]
    }
  },
  methods: {
    async loadStatistics() {
      try {
        const response = await microorganismsApi.getList({page_size: 1000})

        if (response.success) {
          const data = response.data

          // 计算统计数据
          const totalMicroorganisms = data.length
          const significantFindings = data.filter(item =>
              item.significance_level === 'significant'
          ).length
          const withEvidence = data.filter(item =>
              item.experimental_evidence === 'yes'
          ).length
          const highScore = data.filter(item =>
              item.relevance_score >= 80
          ).length

          // 计算不同的代谢通路数量
          const pathways = new Set()
          data.forEach(item => {
            if (item.main_pathway) {
              pathways.add(item.main_pathway)
            }
          })
          const metabolicPathways = pathways.size

          // 更新统计数据
          this.stats = this.stats.map(stat => {
            const values = {
              '微生物记录': totalMicroorganisms,
              '显著相关': significantFindings,
              '代谢通路': metabolicPathways,
              '实验支持': withEvidence,
              '高评分': highScore
            }
            return {
              ...stat,
              value: values[stat.label] || '0'
            }
          })
        }
      } catch (error) {
        console.error('加载统计数据失败:', error)
        // 设置默认值
        this.setDefaultStats()
      }
    },

    setDefaultStats() {
      this.stats = this.stats.map(stat => ({
        ...stat,
        value: '0'
      }))
    }
  },
  mounted() {
    this.loadStatistics()
  }
}
</script>

<style scoped>
.modern-stats {
  padding: 4rem 0;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.stat-card {
  border: none;
  border-radius: 16px;
  transition: all 0.3s ease;
  margin-bottom: 1.5rem;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
}

.stat-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
}

.stat-content {
  display: flex;
  align-items: center;
  padding: 1.5rem;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 1.5rem;
  color: white;
  font-size: 1.8rem;
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 2.2rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 0.25rem;
  line-height: 1;
}

.stat-label {
  font-size: 1.1rem;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 0.25rem;
}

.stat-desc {
  font-size: 0.85rem;
  color: #7f8c8d;
  font-weight: 500;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .stat-content {
    flex-direction: column;
    text-align: center;
    padding: 1rem;
  }

  .stat-icon {
    margin-right: 0;
    margin-bottom: 1rem;
    width: 50px;
    height: 50px;
    font-size: 1.5rem;
  }

  .stat-number {
    font-size: 1.8rem;
  }

  .stat-label {
    font-size: 1rem;
  }

  .stat-desc {
    font-size: 0.8rem;
  }
}

@media (max-width: 480px) {
  .stat-number {
    font-size: 1.6rem;
  }

  .stat-label {
    font-size: 0.9rem;
  }
}
</style>