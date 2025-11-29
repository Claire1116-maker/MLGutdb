import Vue from 'vue'
import App from './App.vue'
import router from './router'

// 引入Element UI (Vue 2版本)
import ElementUI from 'element-ui'
import 'element-ui/lib/theme-chalk/index.css'

// 引入Material Design Icons
import '@mdi/font/css/materialdesignicons.min.css'

// 原有样式引入
import 'semantic-ui-css/semantic.min.css'
import 'swiper/swiper-bundle.min.css'
import 'leaflet/dist/leaflet.css'
import 'animate.css/animate.min.css'

// 引入jQuery
import jQuery from 'jquery'
window.$ = window.jQuery = jQuery

// 使用Element UI
Vue.use(ElementUI)

new Vue({
    router,
    render: h => h(App)
}).$mount('#app')