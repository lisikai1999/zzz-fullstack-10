import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import AlignmentView from './views/AlignmentView.vue'
import PhyloView from './views/PhyloView.vue'
import OrfView from './views/OrfView.vue'

const routes = [
  { path: '/', redirect: '/alignment' },
  { path: '/alignment', component: AlignmentView, meta: { title: '序列比对' } },
  { path: '/phylo', component: PhyloView, meta: { title: '系统发育树' } },
  { path: '/orf', component: OrfView, meta: { title: 'ORF查找' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

const app = createApp(App)
app.use(router)
app.mount('#app')
