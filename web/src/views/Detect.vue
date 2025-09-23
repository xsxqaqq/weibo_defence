<!-- filepath: d:\python\weibo_defence\web\src\views\Detect.vue -->
<template>
  <main>
    <el-button type="primary" @click="loadWeiboList">加载微博内容</el-button>
    <el-table :data="weiboList" style="width: 100%; margin-top: 20px;">
      <el-table-column prop="content" label="微博内容" width="500" />
      <el-table-column label="检测结果">
        <template #default="scope">
          <div v-if="scope.row.loading">
            <el-icon><i class="el-icon-loading"></i></el-icon> 检测中...
          </div>
          <div v-else>
            <span v-if="scope.row.result">{{ scope.row.result }}</span>
            <el-button v-else type="success" size="small" @click="detect(scope.$index)">检测</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>
    <el-button type="warning" style="margin-top:20px;" @click="detectAll" :loading="detectingAll">批量检测全部</el-button>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import axios from '../api/http'

interface WeiboItem {
  content: string
  result?: string
  loading?: boolean
}

const weiboList = ref<WeiboItem[]>([])
const detectingAll = ref(false)

// 1. 加载data.txt内容（后端需提供API返回微博内容列表）
async function loadWeiboList() {
  const res = await axios.get('/weibo_list')
  weiboList.value = res.data.map((item: any) => ({
    content: item.content,
    result: '',
    loading: false
  }))
}

// 2. 单条检测
async function detect(idx: number) {
  const item = weiboList.value[idx]
  if (!item) return 
  item.loading = true
  try {
    const res = await axios.post('/detect_harmful', { text: item.content })
    item.result = res.data.result
  } catch (e) {
    item.result = '检测失败'
  }
  item.loading = false
}

// 3. 批量检测
async function detectAll() {
  detectingAll.value = true
  for (let i = 0; i < weiboList.value.length; i++) {
    const item = weiboList.value[i]
    if (item && !item.result) {
      await detect(i)
    }
  }
  detectingAll.value = false
}
</script>