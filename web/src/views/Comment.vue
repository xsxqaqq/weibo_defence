<template>
  <el-card>
    <template #header>评论微博</template>
    <el-form label-width="72px" @submit.prevent>
      <el-form-item label="微博ID">
        <el-input v-model="weiboId" placeholder="请输入微博ID" />
      </el-form-item>
      <el-form-item label="内容">
        <el-input v-model="content" type="textarea" :rows="4" placeholder="请输入评论内容" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="sendOne">评论</el-button>
        <el-button :loading="loadingMulti" @click="sendMulti">批量评论(5条)</el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { http } from '../api/http'
import { ElMessage } from 'element-plus'

const weiboId = ref('')
const content = ref('')
const loading = ref(false)
const loadingMulti = ref(false)

async function sendOne() {
  loading.value = true
  try {
    await http.post('/comment', { id: weiboId.value, content: content.value })
    ElMessage.success('评论成功')
  } finally {
    loading.value = false
  }
}

async function sendMulti() {
  loadingMulti.value = true
  try {
    await http.post('/muti_comment', { id: weiboId.value })
    ElMessage.success('批量评论成功')
  } finally {
    loadingMulti.value = false
  }
}
</script>


