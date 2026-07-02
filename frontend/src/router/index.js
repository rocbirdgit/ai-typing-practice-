import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/home/Home.vue')
  },
  {
    path: '/typing',
    name: 'Typing',
    component: () => import('@/views/typing/Typing.vue')
  },
  {
    path: '/typing/result',
    name: 'TypingResult',
    component: () => import('@/views/typing/TypingResult.vue')
  },
  {
    path: '/typing/ai',
    name: 'TypingAI',
    component: () => import('@/views/ai/TypingAI.vue')
  },
  {
    path: '/competition',
    name: 'Competition',
    component: () => import('@/views/competition/Competition.vue')
  },
  {
    path: '/competition/:id',
    name: 'CompetitionRoom',
    component: () => import('@/views/competition/CompetitionRoom.vue')
  },
  {
    path: '/keyboard/basic',
    name: 'BasicKeyboard',
    component: () => import('@/views/typing/BasicKeyboard.vue')
  },
  {
    path: '/keyboard/finger',
    name: 'FingerKeyboard',
    component: () => import('@/views/typing/FingerKeyboard.vue')
  },
  {
    path: '/keyboard/pinyin',
    name: 'PinyinKeyboard',
    component: () => import('@/views/typing/PinyinKeyboard.vue')
  },
  {
    path: '/keyboard/wubi',
    name: 'WubiKeyboard',
    component: () => import('@/views/typing/WubiKeyboard.vue')
  },
  {
    path: '/rankings',
    name: 'Rankings',
    component: () => import('@/views/ranking/Rankings.vue')
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/profile/Profile.vue')
  },
  {
    path: '/articles',
    name: 'Articles',
    component: () => import('@/views/articles/Articles.vue')
  },
  {
    path: '/ai-lab',
    name: 'AILab',
    component: () => import('@/views/ai/AILab.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router