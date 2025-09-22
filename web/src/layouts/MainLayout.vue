<template>
  <div class="layout">
    <aside class="sider">
      <div class="brand">Weibo Tools</div>
      <el-menu :default-active="active" router background-color="#3a4651" text-color="#9ca2a8" active-text-color="#ffffff">
        <el-menu-item index="/hot">热搜</el-menu-item>
        <el-menu-item index="/send">发帖</el-menu-item>
        <el-menu-item index="/comment">评论</el-menu-item>
        <el-menu-item index="/user">用户信息</el-menu-item>
        <el-menu-item index="/spider">爬取内容</el-menu-item>
        <el-menu-item index="/detect">图片检测</el-menu-item>
        <el-menu-item index="/keywords">关键词</el-menu-item>
      </el-menu>
    </aside>
    <div class="main">
      <header class="header">
        <div class="title">管理后台</div>
        <div class="actions">
          <span v-if="username">{{ username }}</span>
          <el-button v-if="username" size="small" @click="logout">退出</el-button>
        </div>
      </header>
      <section class="content">
        <router-view />
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const username = computed(() => auth.username)
const active = ref(route.path)

onMounted(async () => {
  await auth.fetchMe()
  if (!auth.username) router.push('/login')
})

async function logout() {
  await auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { display: grid; grid-template-columns: 230px 1fr; min-height: 100vh; width: 100%; }
.sider { background: #3a4651; color: #fff; padding: 60px 0 50px; position: sticky; top: 0; height: 100vh; }
.brand { color: #fff; text-align: center; font-weight: 600; margin-bottom: 8px; }
.main { display: grid; grid-template-rows: 50px 1fr; width: 100%; }
.header { display:flex; align-items:center; justify-content:space-between; padding: 0 20px; border-bottom: 1px solid #e5e7eb; background: #d7dde4; }
.content { padding: 20px; width: 100%; background: #f0f3f6; }
/* 让页面卡片默认撑满可用宽度 */
:deep(.content > .el-card) { width: 100%; }
/* 去除页面容器默认居中窄宽问题，确保全宽 */
:deep(#app) { width: 100% !important; max-width: none !important; padding: 0 !important; }
</style>


