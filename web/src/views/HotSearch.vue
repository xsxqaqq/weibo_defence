<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span>微博热搜</span>
        <small v-if="currentTime">更新时间：{{ currentTime }}</small>
      </div>
    </template>
    <el-table v-if="!loading" :data="tableData">
      <el-table-column prop="rank" label="#" width="60" />
      <el-table-column label="关键词">
        <template #default="{ row }">
          <a :href="row.url || '#'" target="_blank" rel="noopener noreferrer">{{ row.title }}</a>
        </template>
      </el-table-column>
      <el-table-column prop="heat" label="热度" width="120" />
    </el-table>
    <el-skeleton v-else :rows="6" animated />
    <el-empty v-if="!loading && !tableData.length" description="暂无数据" />
  </el-card>
</template>

<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '../api/http'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const username = computed(() => auth.username)
const items = ref<any[]>([])
const currentTime = ref('')
const loading = ref(false)
const error = ref('')

const tableData = computed(() => {
  // 原热点数据可能是字符串或对象，这里做统一映射
  return (items.value || []).map((it: any, idx: number) => {
    if (typeof it === 'string') {
      const keyword = it
      const url = `https://s.weibo.com/weibo?q=${encodeURIComponent(keyword)}`
      return { rank: idx + 1, title: keyword, heat: '', url }
    }
    const title = it.title || it.word || ''
    const url = it.url || it.link || (title ? `https://s.weibo.com/weibo?q=${encodeURIComponent(title)}` : '')
    return { rank: it.rank || idx + 1, title, heat: it.heat || it.hot || '', url }
  })
})

async function load() {
  loading.value = true
  error.value = ''
  try {
    await auth.fetchMe()
    if (!auth.username) {
      router.push('/login')
      return
    }
    const { data } = await http.get('/hot_search')
    items.value = data?.items || []
    currentTime.value = data?.currentTime || ''
  } catch (e: any) {
    error.value = e?.message || '加载失败'
  } finally {
    loading.value = false
  }
}

function toLogin() {
  router.push('/login')
}

async function doLogout() {
  await auth.logout()
  router.push('/login')
}

onMounted(load)
</script>

<style scoped>
.hot { max-width: 720px; margin: 24px auto; padding: 0 12px; }
.hd { display:flex; justify-content:space-between; align-items:center; margin-bottom: 12px; }
.err { color: #d33; }
ul { list-style: none; padding: 0; }
li { padding: 8px 10px; border-bottom: 1px solid #eee; }
button { margin-left: 8px; }
</style>


