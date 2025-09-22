import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import HotSearch from '../views/HotSearch.vue'
import Send from '../views/Send.vue'
import Comment from '../views/Comment.vue'
import UserInfo from '../views/UserInfo.vue'
import SpiderInfo from '../views/SpiderInfo.vue'
import Detect from '../views/Detect.vue'
import Keywords from '../views/Keywords.vue'
import MainLayout from '../layouts/MainLayout.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: Login },
    {
      path: '/',
      component: MainLayout,
      children: [
        { path: '', redirect: '/hot' },
        { path: 'hot', component: HotSearch },
        { path: 'send', component: Send },
        { path: 'comment', component: Comment },
        { path: 'user', component: UserInfo },
        { path: 'spider', component: SpiderInfo },
        { path: 'detect', component: Detect },
        { path: 'keywords', component: Keywords }
      ]
    }
  ]
})


