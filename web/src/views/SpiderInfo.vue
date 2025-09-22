<template>
  <el-card>
    <template #header>爬取内容</template>
    <el-button type="primary" :loading="loading" @click="load">刷新</el-button>
    <el-input v-model="content" :rows="16" type="textarea" style="margin-top:12px" />
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { http } from '../api/http'

const content = ref('')
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const { data } = await http.get('/spider_info')
    if (data?.empty) {
      content.value = ''
    } else {
      content.value = data?.content || ''
    }
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>


