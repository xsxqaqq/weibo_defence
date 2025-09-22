<template>
  <el-card>
    <template #header>发送微博</template>
    <el-form label-width="72px" @submit.prevent>
      <el-form-item label="话题">
        <el-input v-model="topic" placeholder="请输入话题" />
      </el-form-item>
      <el-form-item label="内容">
        <el-input v-model="content" type="textarea" :rows="4" placeholder="请输入内容" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="sendOne">发送</el-button>
        <el-button :loading="loadingMulti" @click="sendMulti">批量发送(5条)</el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { http } from '../api/http'
import { ElMessage } from 'element-plus'

const topic = ref('')
const content = ref('')
const loading = ref(false)
const loadingMulti = ref(false)

async function sendOne() {
  loading.value = true
  try {
    await http.post('/send', { topic: topic.value, content: content.value })
    ElMessage.success('发送成功')
  } finally {
    loading.value = false
  }
}

async function sendMulti() {
  loadingMulti.value = true
  try {
    await http.post('/muti_send', { topic: topic.value })
    ElMessage.success('批量发送成功')
  } finally {
    loadingMulti.value = false
  }
}
</script>


