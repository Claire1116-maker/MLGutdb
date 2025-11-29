<template>
  <div class="standards">
    <Header />
    <div class="main-content" style="padding-top: 100px;">
      <h1>标准规范</h1>
      <p>标准规范页面内容正在开发中...</p>
      <router-link to="/">返回首页</router-link>
    </div>
  </div>
</template>

<script>
import Header from '@/components/Header.vue'

export default {
  name: 'Standards',
  components: {
    Header
  }
}
</script>