<template>
  <footer class="compact-footer">
    <div class="footer-content">
      <!-- 主要内容 -->
      <div class="footer-main">
        <div class="footer-brand">
          <div class="logo-icon">
            <img src="/img/MLGutLogo.png" alt="MLGutLogo" class="logo-image">
          </div>
          <span class="brand-text">MLGutDB</span>
        </div>

        <div class="footer-links">
          <a href="/services" class="footer-link">数据资源</a>
          <a href="/tools" class="footer-link">计算分析</a>
        </div>
      </div>

      <!-- 底部信息 -->
      <div class="footer-info">
        <span class="copyright">&copy; 2025北京科技大学化生112实验室</span>
        <span class="divider">|</span>
        <span class="contact">contact@cncb.ac.cn本页网址</span>
        <span class="divider">|</span>
        <span class="address">北京·海淀</span>
      </div>
    </div>
  </footer>
</template>

<script>
export default {
  name: 'Footer'
}
</script>

<style scoped>
.compact-footer {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1rem 0 0.75rem; /* 减少上下padding */
  margin-top: 1rem; /* 大幅减少上边距 */
  position: relative;
  overflow: hidden;
  border-top: 1px solid rgba(255, 255, 255, 0.1); /* 添加顶部边框 */
}

/* 背景装饰 */
.compact-footer::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background:
      radial-gradient(circle at 20% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
      radial-gradient(circle at 80% 20%, rgba(255, 255, 255, 0.05) 0%, transparent 50%);
  pointer-events: none;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem;
  position: relative;
  z-index: 2;
}

/* 主要区域 */
.footer-main {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem; /* 减少下边距 */
  padding-bottom: 0.75rem; /* 减少内边距 */
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

/* 品牌区域 */
.footer-brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-weight: 700;
  font-size: 1.1rem;
}

.logo-icon {
  width: 44px;
  height: 44px;
  /*background: rgba(255, 255, 255, 0.1);*/
  border-radius: 8px;
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0; /* 防止在 flex 布局中被压缩 */
}

.logo-image {
  max-width: 100%;
  max-height: 100%;
  height: auto;
  width: auto;
  display: block;
}

.brand-text {
  color: rgba(255, 255, 255, 0.95);
}

/* 链接区域 */
.footer-links {
  display: flex;
  gap: 2rem;
}

.footer-link {
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 500;
  transition: all 0.3s ease;
  position: relative;
  padding: 0.25rem 0;
}

.footer-link:hover {
  color: white;
  transform: translateY(-1px);
}

.footer-link::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  width: 0;
  height: 2px;
  background: rgba(255, 255, 255, 0.8);
  transition: width 0.3s ease;
}

.footer-link:hover::after {
  width: 100%;
}

/* 底部信息 */
.footer-info {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.85rem;
}

.divider {
  color: rgba(255, 255, 255, 0.4);
}

.contact, .address {
  transition: color 0.3s ease;
}

.contact:hover, .address:hover {
  color: white;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .compact-footer {
    padding: 0.75rem 0 0.5rem; /* 移动端进一步减少padding */
    margin-top: 0.5rem; /* 移动端更小的上边距 */
  }

  .footer-content {
    padding: 0 1rem;
  }

  .footer-main {
    flex-direction: column;
    gap: 0.75rem; /* 减少间距 */
    text-align: center;
    padding-bottom: 0.75rem;
    margin-bottom: 0.5rem;
  }

  .footer-links {
    gap: 1.5rem;
    flex-wrap: wrap;
    justify-content: center;
  }

  .footer-info {
    flex-direction: column;
    gap: 0.5rem;
  }

  .divider {
    display: none;
  }
}

@media (max-width: 480px) {
  .footer-links {
    gap: 1rem;
  }

  .footer-link {
    font-size: 0.85rem;
  }

  .footer-info {
    font-size: 0.8rem;
  }
}
</style>