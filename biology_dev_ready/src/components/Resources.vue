
<template>
  <div class="resources-section">
    <!-- 背景装饰 -->
    <div class="background-elements">
      <div class="bg-circle circle-1"></div>
      <div class="bg-circle circle-2"></div>
      <div class="bg-circle circle-3"></div>
      <div class="bg-blur blur-1"></div>
      <div class="bg-blur blur-2"></div>
    </div>

    <div class="container">
      <!-- 数据资源部分 -->
      <div class="section-header">
        <div class="title-wrapper">
          <div class="title-icon">
            <i class="mdi mdi-server"></i>
          </div>
          <div>
            <h2 class="section-title">数据资源</h2>
            <p class="section-subtitle">探索丰富的生物信息数据资源与服务</p>
          </div>
        </div>
        <router-link to="/services" class="view-all-btn">
          <span>查看所有数据资源</span>
          <i class="mdi mdi-arrow-right"></i>
        </router-link>
      </div>

      <!-- 数据资源网格 -->
      <div class="resources-grid">
        <!-- 左侧小卡片 -->
        <div class="left-column">
          <div class="resource-card"
               v-for="resource in leftResources"
               :key="resource.id"
               :style="{ '--card-color': resource.color }"
               @click="openLink(resource.link)">
            <div class="card-header">
              <div class="card-icon" :style="{ background: resource.gradient }">
                <i :class="resource.icon"></i>
              </div>
              <h3 class="card-title">{{ resource.title }}</h3>
            </div>
            <p class="card-description">{{ resource.description }}</p>
            <div class="card-footer">
              <span class="action-text">立即使用</span>
              <div class="arrow-icon">
                <i class="mdi mdi-arrow-right"></i>
              </div>
            </div>
            <div class="card-hover-effect"></div>
          </div>
        </div>

        <!-- 右侧大卡片 -->
        <div class="right-column">
          <div class="resource-card large"
               v-for="resource in rightResources"
               :key="resource.id"
               :style="{ '--card-color': resource.color }"
               @click="openLink(resource.link)">
            <div class="card-bg" :style="{ background: resource.gradient }"></div>
            <div class="card-content">
              <div class="card-icon" :style="{ background: resource.gradient }">
                <i :class="resource.icon"></i>
              </div>
              <h3 class="card-title">{{ resource.title }}</h3>
              <p class="card-description">{{ resource.description }}</p>
              <div class="card-footer">
                <span class="action-text">探索更多</span>
                <div class="arrow-icon">
                  <i class="mdi mdi-arrow-right"></i>
                </div>
              </div>
            </div>
            <div class="card-hover-effect"></div>
          </div>
        </div>
      </div>

      <!-- 常用数据库部分 -->
      <div class="database-section">
        <div class="section-header">
          <div class="title-wrapper">
            <div class="title-icon">
              <i class="mdi mdi-database"></i>
            </div>
            <div>
              <h2 class="section-title">常用基因</h2>
              <p class="section-subtitle">访问专业的生物信息数据库</p>
            </div>
          </div>
        </div>

        <!-- 基因轮播 -->
        <div class="database-carousel">
          <div class="carousel-container">
            <div class="carousel-track" :style="carouselStyle">
              <div class="carousel-slide" v-for="(dbGroup, index) in databaseGroups" :key="index">
                <div class="database-grid">
                  <div class="database-card"
                       v-for="db in dbGroup"
                       :key="db.id"
                       :style="{ '--db-color': db.color }"
                       @click="openLink(db.link)">
                    <div class="db-header">
                      <div class="db-icon" :style="{ background: db.gradient }">
                        <i :class="db.icon"></i>
                      </div>
                      <h4 class="db-name">{{ db.name }}</h4>
                    </div>
                    <p class="db-description">{{ db.description }}</p>
                    <div class="db-footer">
                      <span class="db-action">访问数据库</span>
                      <i class="mdi mdi-open-in-new"></i>
                    </div>
                    <div class="db-glow" :style="{ background: db.gradient }"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 轮播控制 -->
          <div class="carousel-controls">
            <button class="control-btn prev" @click="prevSlide">
              <i class="mdi mdi-chevron-left"></i>
            </button>
            <div class="carousel-indicators">
              <div v-for="(_, index) in databaseGroups"
                   :key="index"
                   class="indicator"
                   :class="{ active: currentSlide === index }"
                   @click="goToSlide(index)">
                <div class="indicator-progress"></div>
              </div>
            </div>
            <button class="control-btn next" @click="nextSlide">
              <i class="mdi mdi-chevron-right"></i>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<template>
  <div class="resources-section">
    <!-- 背景装饰 -->
    <div class="background-elements">
      <div class="bg-circle circle-1"></div>
      <div class="bg-circle circle-2"></div>
      <div class="bg-circle circle-3"></div>
      <div class="bg-blur blur-1"></div>
      <div class="bg-blur blur-2"></div>
    </div>

    <div class="container">
      <!-- 数据资源部分 -->
      <div class="section-header">
        <div class="title-wrapper">
          <div class="title-icon">
            <i class="mdi mdi-server"></i>
          </div>
          <div>
            <h2 class="section-title">微生物数据</h2>
            <p class="section-subtitle">探索阿尔茨海默病相关的肠道微生物数据</p>
          </div>
        </div>
        <router-link to="/microorganisms" class="view-all-btn">
          <span>查看所有微生物数据</span>
          <i class="mdi mdi-arrow-right"></i>
        </router-link>
      </div>

      <!-- 微生物数据网格 -->
      <div class="resources-grid">
        <!-- 左侧小卡片 -->
        <div class="left-column">
          <div class="resource-card"
               v-for="microbe in leftMicrobes"
               :key="microbe.id"
               :style="{ '--card-color': microbe.color }"
               @click="viewMicroorganismDetail(microbe)">
            <div class="card-header">
              <div class="card-icon" :style="{ background: microbe.gradient }">
                <i :class="getMicrobeIcon(microbe.relative_abundance_change)"></i>
              </div>
              <h3 class="card-title">{{ microbe.microorganism }}</h3>
            </div>
            <p class="card-description">{{ getMicrobeDescription(microbe) }}</p>
            <div class="card-footer">
              <span class="action-text">查看详情</span>
              <div class="arrow-icon">
                <i class="mdi mdi-arrow-right"></i>
              </div>
            </div>
            <div class="card-hover-effect"></div>
          </div>
        </div>

        <!-- 右侧大卡片 -->
        <div class="right-column">
          <div class="resource-card large"
               v-for="microbe in rightMicrobes"
               :key="microbe.id"
               :style="{ '--card-color': microbe.color }"
               @click="viewMicroorganismDetail(microbe)">
            <div class="card-bg" :style="{ background: microbe.gradient }"></div>
            <div class="card-content">
              <div class="card-icon" :style="{ background: microbe.gradient }">
                <i :class="getMicrobeIcon(microbe.relative_abundance_change)"></i>
              </div>
              <h3 class="card-title">{{ microbe.microorganism }}</h3>
              <p class="card-description">{{ getMicrobeDescription(microbe) }}</p>
              <div class="card-meta">
                <span class="meta-tag" :class="getAbundanceClass(microbe.relative_abundance_change)">
                  {{ microbe.relative_abundance_change === 'increased' ? '丰度增加' : '丰度减少' }}
                </span>
                <span class="meta-tag" :class="getSignificanceClass(microbe.significance_level)">
                  {{ getSignificanceText(microbe.significance_level) }}
                </span>
                <span class="meta-score">
                  评分: {{ microbe.relevance_score }}
                </span>
              </div>
              <div class="card-footer">
                <span class="action-text">探索详情</span>
                <div class="arrow-icon">
                  <i class="mdi mdi-arrow-right"></i>
                </div>
              </div>
            </div>
            <div class="card-hover-effect"></div>
          </div>
        </div>
      </div>

      <!-- 常用微生物部分 -->
      <div class="database-section">
        <div class="section-header">
          <div class="title-wrapper">
            <div class="title-icon">
              <i class="mdi mdi-bacteria"></i>
            </div>
            <div>
              <h2 class="section-title">热门微生物</h2>
              <p class="section-subtitle">探索与阿尔茨海默病密切相关的肠道微生物</p>
            </div>
          </div>
        </div>

        <!-- 微生物轮播 -->
        <div class="database-carousel">
          <div class="carousel-container">
            <div class="carousel-track" :style="carouselStyle">
              <div class="carousel-slide" v-for="(microbeGroup, index) in microbeGroups" :key="index">
                <div class="database-grid">
                  <div class="database-card"
                       v-for="microbe in microbeGroup"
                       :key="microbe.id"
                       :style="{ '--db-color': microbe.color }"
                       @click="viewMicroorganismDetail(microbe)">
                    <div class="db-header">
                      <div class="db-icon" :style="{ background: microbe.gradient }">
                        <i :class="getMicrobeIcon(microbe.relative_abundance_change)"></i>
                      </div>
                      <h4 class="db-name">{{ microbe.microorganism }}</h4>
                    </div>
                    <p class="db-description">{{ getShortDescription(microbe) }}</p>
                    <div class="db-meta">
                      <span class="db-tag" :class="getAbundanceClass(microbe.relative_abundance_change)">
                        {{ microbe.relative_abundance_change === 'increased' ? '增加' : '减少' }}
                      </span>
                      <span class="db-score">
                        {{ microbe.relevance_score }}分
                      </span>
                    </div>
                    <div class="db-footer">
                      <span class="db-action">查看详情</span>
                      <i class="mdi mdi-arrow-right"></i>
                    </div>
                    <div class="db-glow" :style="{ background: microbe.gradient }"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 轮播控制 -->
          <div class="carousel-controls">
            <button class="control-btn prev" @click="prevSlide">
              <i class="mdi mdi-chevron-left"></i>
            </button>
            <div class="carousel-indicators">
              <div v-for="(_, index) in microbeGroups"
                   :key="index"
                   class="indicator"
                   :class="{ active: currentSlide === index }"
                   @click="goToSlide(index)">
                <div class="indicator-progress"></div>
              </div>
            </div>
            <button class="control-btn next" @click="nextSlide">
              <i class="mdi mdi-chevron-right"></i>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { microorganismsApi } from '@/api/microorganisms'

// 颜色配置
const COLOR_SCHEMES = [
  { gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: '#667eea' },
  { gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)', color: '#f5576c' },
  { gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)', color: '#00f2fe' },
  { gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)', color: '#38f9d7' },
  { gradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)', color: '#fa709a' },
  { gradient: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)', color: '#ff6b6b' },
  { gradient: 'linear-gradient(135deg, #a1c4fd 0%, #c2e9fb 100%)', color: '#4dabf7' },
  { gradient: 'linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%)', color: '#69db7c' },
  { gradient: 'linear-gradient(135deg, #f6d365 0%, #fda085 100%)', color: '#ff922b' },
  { gradient: 'linear-gradient(135deg, #e0c3fc 0%, #8ec5fc 100%)', color: '#9775fa' },
  { gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)', color: '#e64980' },
  { gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)', color: '#339af0' }
]

export default {
  name: 'Resources',
  data() {
    return {
      currentSlide: 0,
      carouselInterval: null,
      microorganisms: [],
      loading: false
    }
  },
  computed: {
    carouselStyle() {
      return {
        transform: `translateX(-${this.currentSlide * 100}%)`
      }
    },

    // 左侧小卡片数据（前3个）
    leftMicrobes() {
      return this.microorganisms.slice(0, 3).map((microbe, index) => ({
        ...microbe,
        ...COLOR_SCHEMES[index % COLOR_SCHEMES.length]
      }))
    },

    // 右侧大卡片数据（第4-5个）
    rightMicrobes() {
      return this.microorganisms.slice(3, 5).map((microbe, index) => ({
        ...microbe,
        ...COLOR_SCHEMES[(index + 3) % COLOR_SCHEMES.length]
      }))
    },

    // 轮播数据分组（每组4个）
    microbeGroups() {
      const groups = []
      const remainingMicrobes = this.microorganisms.slice(5) // 从第6个开始

      for (let i = 0; i < remainingMicrobes.length; i += 4) {
        const group = remainingMicrobes.slice(i, i + 4).map((microbe, index) => ({
          ...microbe,
          ...COLOR_SCHEMES[(i + index + 5) % COLOR_SCHEMES.length]
        }))
        if (group.length > 0) {
          groups.push(group)
        }
      }

      return groups
    }
  },
  methods: {
    // 加载微生物数据
    async loadMicroorganisms() {
      this.loading = true
      try {
        const response = await microorganismsApi.getList({
          page_size: 20, // 加载前20个
          sort_by: 'relevance_score',
          sort_order: 'desc'
        })

        if (response.success) {
          this.microorganisms = response.data
          console.log('加载微生物数据成功:', this.microorganisms.length)
        } else {
          console.error('加载微生物数据失败:', response.error)
        }
      } catch (error) {
        console.error('加载微生物数据错误:', error)
      } finally {
        this.loading = false
      }
    },

    // 查看微生物详情
    viewMicroorganismDetail(microbe) {
      this.$router.push({
        path: '/microorganisms',
        query: { highlight: microbe.id }
      })
    },

    // 获取微生物描述
    getMicrobeDescription(microbe) {
      const parts = []
      if (microbe.main_pathway) {
        parts.push(`代谢通路: ${microbe.main_pathway}`)
      }
      if (microbe.main_metabolite) {
        parts.push(`代谢产物: ${microbe.main_metabolite}`)
      }
      if (parts.length === 0) {
        return '与阿尔茨海默病相关的肠道微生物'
      }
      return parts.join(' | ')
    },

    // 获取简短描述
    getShortDescription(microbe) {
      if (microbe.main_pathway) {
        return microbe.main_pathway.length > 30
            ? microbe.main_pathway.substring(0, 30) + '...'
            : microbe.main_pathway
      }
      return '阿尔茨海默病相关微生物'
    },

    // 获取微生物图标
    getMicrobeIcon(abundanceChange) {
      return abundanceChange === 'increased' ? 'mdi mdi-arrow-up' : 'mdi mdi-arrow-down'
    },

    // 获取丰度变化样式类
    getAbundanceClass(abundanceChange) {
      return abundanceChange === 'increased' ? 'abundance-increased' : 'abundance-decreased'
    },

    // 获取显著性样式类
    getSignificanceClass(level) {
      const classes = {
        significant: 'significant',
        unclear: 'unclear',
        unknown: 'unknown'
      }
      return classes[level] || 'unknown'
    },

    // 获取显著性文本
    getSignificanceText(level) {
      const texts = {
        significant: '显著',
        unclear: '不明确',
        unknown: '未知'
      }
      return texts[level] || level
    },

    // 轮播控制方法
    nextSlide() {
      this.currentSlide = (this.currentSlide + 1) % this.microbeGroups.length
      this.resetAutoPlay()
    },

    prevSlide() {
      this.currentSlide = this.currentSlide === 0 ? this.microbeGroups.length - 1 : this.currentSlide - 1
      this.resetAutoPlay()
    },

    goToSlide(index) {
      this.currentSlide = index
      this.resetAutoPlay()
    },

    startAutoPlay() {
      this.carouselInterval = setInterval(() => {
        this.nextSlide()
      }, 5000)
    },

    resetAutoPlay() {
      this.stopAutoPlay()
      this.startAutoPlay()
    },

    stopAutoPlay() {
      if (this.carouselInterval) {
        clearInterval(this.carouselInterval)
      }
    }
  },
  mounted() {
    this.loadMicroorganisms()
    this.startAutoPlay()
  },
  beforeDestroy() {
    this.stopAutoPlay()
  }
}
</script>



<style scoped>
/* 添加新的样式类 */
.card-meta {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin-bottom: 1rem;
}

.meta-tag {
  padding: 0.3rem 0.8rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
}

.meta-score {
  padding: 0.3rem 0.8rem;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
  color: white;
}

.abundance-increased {
  background: #f56c6c;
  color: white;
}

.abundance-decreased {
  background: #67c23a;
  color: white;
}

.significant {
  background: #67c23a;
  color: white;
}

.unclear {
  background: #e6a23c;
  color: white;
}

.unknown {
  background: #909399;
  color: white;
}

.db-meta {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}

.db-tag {
  padding: 0.2rem 0.6rem;
  border-radius: 10px;
  font-size: 0.75rem;
  font-weight: 500;
}

.db-score {
  padding: 0.2rem 0.6rem;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 10px;
  font-size: 0.75rem;
  font-weight: 500;
  color: white;
}
.resources-section {
  padding: 5rem 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
}

/* 背景装饰元素 */
.background-elements {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.bg-circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  animation: float 6s ease-in-out infinite;
}

.circle-1 {
  width: 300px;
  height: 300px;
  top: -150px;
  right: -100px;
  animation-delay: 0s;
}

.circle-2 {
  width: 200px;
  height: 200px;
  bottom: -50px;
  left: -50px;
  animation-delay: 2s;
}

.circle-3 {
  width: 150px;
  height: 150px;
  top: 50%;
  right: 10%;
  animation-delay: 4s;
}

.bg-blur {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.05);
  filter: blur(40px);
}

.blur-1 {
  width: 400px;
  height: 400px;
  top: -200px;
  left: -200px;
}

.blur-2 {
  width: 300px;
  height: 300px;
  bottom: -150px;
  right: -150px;
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(180deg); }
}

.container {
  position: relative;
  z-index: 2;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem;
}

/* 标题区域 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 4rem;
}

.title-wrapper {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.title-icon {
  width: 80px;
  height: 80px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.title-icon i {
  font-size: 2.5rem;
  color: white;
}

.section-title {
  font-size: 3rem;
  font-weight: 800;
  color: white;
  margin: 0;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.section-subtitle {
  color: rgba(255, 255, 255, 0.8);
  font-size: 1.2rem;
  margin: 0.5rem 0 0 0;
  font-weight: 500;
}

.view-all-btn {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 2rem;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  text-decoration: none;
  border-radius: 50px;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  transition: all 0.3s ease;
  font-weight: 600;
}

.view-all-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateX(10px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

/* 资源网格布局 */
.resources-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 2rem;
  margin-bottom: 6rem;
}

.left-column {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.right-column {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

/* 资源卡片样式 */
.resource-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 24px;
  padding: 2rem;
  box-shadow: 0 8px 40px rgba(0, 0, 0, 0.1);
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  cursor: pointer;
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.resource-card.large {
  flex: 1;
  min-height: 300px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.resource-card:hover {
  transform: translateY(-12px) scale(1.02);
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.15);
}

.resource-card.large:hover {
  transform: translateY(-8px) scale(1.01);
}

.card-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  opacity: 0.1;
  transition: opacity 0.3s ease;
}

.resource-card:hover .card-bg {
  opacity: 0.2;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.card-icon {
  width: 60px;
  height: 60px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.8rem;
  flex-shrink: 0;
}

.card-title {
  font-size: 1.4rem;
  font-weight: 700;
  color: #2c3e50;
  margin: 0;
  line-height: 1.3;
}

.card-description {
  color: #6c757d;
  font-size: 0.95rem;
  line-height: 1.6;
  margin-bottom: 1.5rem;
}

.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.action-text {
  color: var(--card-color);
  font-weight: 600;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.arrow-icon {
  width: 32px;
  height: 32px;
  background: var(--card-color);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.resource-card:hover .action-text {
  transform: translateX(5px);
}

.resource-card:hover .arrow-icon {
  transform: translateX(5px) scale(1.1);
}

.card-hover-effect {
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4), transparent);
  transition: left 0.6s ease;
}

.resource-card:hover .card-hover-effect {
  left: 100%;
}

/* 数据库部分 */
.database-section {
  position: relative;
}

.database-carousel {
  position: relative;
}

.carousel-container {
  overflow: hidden;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  padding: 2rem;
}

.carousel-track {
  display: flex;
  transition: transform 0.6s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.carousel-slide {
  min-width: 100%;
  flex-shrink: 0;
}

.database-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.5rem;
}

/* 数据库卡片样式 */
.database-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  cursor: pointer;
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.database-card:hover {
  transform: translateY(-8px) scale(1.03);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.15);
}

.db-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.db-icon {
  width: 70px;
  height: 70px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 2rem;
  flex-shrink: 0;
  transition: all 0.3s ease;
}

.database-card:hover .db-icon {
  transform: scale(1.1) rotate(5deg);
}

.db-name {
  font-size: 1.3rem;
  font-weight: 700;
  color: #2c3e50;
  margin: 0;
}

.db-description {
  color: #6c757d;
  font-size: 0.9rem;
  line-height: 1.5;
  margin-bottom: 1.5rem;
}

.db-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.db-action {
  color: var(--db-color);
  font-weight: 600;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.database-card:hover .db-action {
  transform: translateX(3px);
}

.db-glow {
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  opacity: 0.1;
  transition: left 0.6s ease;
}

.database-card:hover .db-glow {
  left: 100%;
}

/* 轮播控制 */
.carousel-controls {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 2rem;
  margin-top: 2rem;
}

.control-btn {
  width: 60px;
  height: 60px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
}

.control-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
  transform: scale(1.1);
}

.carousel-indicators {
  display: flex;
  gap: 0.5rem;
}

.indicator {
  width: 40px;
  height: 4px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
  cursor: pointer;
  overflow: hidden;
  position: relative;
}

.indicator.active {
  background: rgba(255, 255, 255, 0.5);
}

.indicator-progress {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  width: 0%;
  background: white;
  animation: progress 5s linear infinite;
}

.indicator.active .indicator-progress {
  animation-play-state: running;
}

@keyframes progress {
  0% { width: 0%; }
  100% { width: 100%; }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .resources-grid {
    grid-template-columns: 1fr;
  }

  .database-grid {
    grid-template-columns: 1fr;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 2rem;
  }

  .section-title {
    font-size: 2.2rem;
  }

  .title-icon {
    width: 60px;
    height: 60px;
  }

  .title-icon i {
    font-size: 2rem;
  }

  .carousel-controls {
    gap: 1rem;
  }

  .control-btn {
    width: 50px;
    height: 50px;
  }
}
</style>