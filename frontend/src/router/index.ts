import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/grammar'
    },
    {
      path: '/grammar',
      name: 'grammar',
      component: () => import('../components/grammar/GrammarEditor.vue')
    },
    {
      path: '/cyk',
      name: 'cyk',
      component: () => import('../components/cfg/CYKPage.vue')
    },
    {
      path: '/dependency',
      name: 'dependency',
      component: () => import('../components/dependency/DepPage.vue')
    }
  ]
})

export default router
