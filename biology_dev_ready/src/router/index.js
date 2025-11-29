import Vue from 'vue'
import VueRouter from 'vue-router'
import Home from '../views/Home.vue'
import AbundanceAnalysis from '../components/analysis/AbundanceAnalysis.vue'  // 修改路径
import CorrelationAnalysis from '../components/analysis/CorrelationAnalysis.vue'
import DataExplorer from '../views/DataExplorer.vue'  // 数据探索
import AnalysisPage from '../views/AnalysisPage.vue'  // 分析页面

// 导入 analysis 目录下的页面
import DifferentialAnalysis from '../components/analysis/DifferentialAnalysis.vue'  // 差异分析
import EnrichmentAnalysis from '../components/analysis/EnrichmentAnalysis.vue'  // 富集分析
import NetworkAnalysis from '../components/analysis/NetworkAnalysis.vue'  // 网络分析
import PathwayAnalysis from '../components/analysis/PathwayAnalysis.vue'  // 代谢通路分析
import InteractiveVisualization from '../components/analysis/InteractiveVisualization.vue'  // 交互式可视化
import CustomAnalysis from '../components/analysis/CustomAnalysis.vue'  // 自定义分析

// 导入机器学习相关页面
import ClassificationAnalysis from '../components/analysis/ClassificationAnalysis.vue'  // 疾病分类
import ClusteringAnalysis from '../components/analysis/ClusteringAnalysis.vue'  // 聚类分析
import PredictionAnalysis from '../components/analysis/PredictionAnalysis.vue'  // 风险预测

Vue.use(VueRouter)

const routes = [
    {
        path: '/',
        name: 'Home',
        component: Home
    },
    {
        path: '/tools',
        name: 'Tools',
        component: () => import('../views/Tools.vue')
    },
    {
        path: '/standards',
        name: 'Standards',
        component: () => import('../views/Standards.vue')
    },
    {
        path: '/nodes',
        name: 'Nodes',
        component: () => import('../views/Nodes.vue')
    },
    {
        path: '/search-results',  // 改为 search-results
        name: 'SearchResults',
        component: () => import('../views/SearchResults.vue')
    },
    {
        path: '/microorganisms',
        name: 'Microorganisms',
        component: () => import('../views/Microorganisms.vue')
    },
    // 新添加的路由
    {
        path: '/abundance-analysis',
        name: 'AbundanceAnalysis',
        component: AbundanceAnalysis
    },
    {
        path: '/correlation-analysis',
        name: 'CorrelationAnalysis',
        component: CorrelationAnalysis
    },
    {
        path: '/data-explorer',
        name: 'DataExplorer',
        component: DataExplorer  // 路由到数据探索页面
    },
    {
        path: '/analysis-page',
        name: 'AnalysisPage',
        component: AnalysisPage  // 路由到通用分析页面
    },
    {
        path: '/pathway-analysis',
        name: 'PathwayAnalysis',
        component: PathwayAnalysis  // 代谢通路分析页面
    },
    // 分析页面的具体路由
    {
        path: '/differential-analysis',
        name: 'DifferentialAnalysis',
        component: DifferentialAnalysis  // 差异分析页面
    },
    {
        path: '/enrichment-analysis',
        name: 'EnrichmentAnalysis',
        component: EnrichmentAnalysis  // 富集分析页面
    },
    {
        path: '/network-analysis',
        name: 'NetworkAnalysis',
        component: NetworkAnalysis  // 网络分析页面
    },
    // 机器学习页面路由
    {
        path: '/classification-analysis',
        name: 'ClassificationAnalysis',
        component: ClassificationAnalysis  // 疾病分类页面
    },
    {
        path: '/clustering-analysis',
        name: 'ClusteringAnalysis',
        component: ClusteringAnalysis  // 聚类分析页面
    },
    {
        path: '/prediction-analysis',
        name: 'PredictionAnalysis',
        component: PredictionAnalysis  // 风险预测页面
    },
    {
        path: '/interactive-visualization',
        name: 'InteractiveVisualization',
        component: InteractiveVisualization  // 交互式可视化页面
    },
    {
        path: '/custom-analysis',
        name: 'CustomAnalysis',
        component: CustomAnalysis  // 自定义分析页面
    }
]

const router = new VueRouter({
    mode: 'history',
    base: process.env.BASE_URL,
    routes
})

export default router