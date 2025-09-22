<template>
  <el-card v-loading="loading" element-loading-text="检测中..." element-loading-background="rgba(255,255,255,.6)">
    <template #header>图片检测</template>
    <el-upload
      action="/api/detect"
      :with-credentials="true"
      :show-file-list="false"
      name="image"
      :on-success="onSuccess"
      :on-error="onError"
      accept="image/*"
      :on-progress="onProgress"
    >
      <el-button type="primary">上传图片进行检测</el-button>
    </el-upload>

    <el-result v-if="result !== null" :icon="result ? 'error' : 'success'" title="检测结果">
      <template #sub-title>
        <div>疑似涉黄：{{ result ? '是' : '否' }}</div>
        <div style="margin-top:6px">详情：<code>{{ inspect }}</code></div>
      </template>
    </el-result>
  </el-card>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const result = ref<boolean | null>(null)
const inspect = ref<string>('')
const loading = ref(false)

function onSuccess(resp: any) {
  result.value = !!resp?.result
  inspect.value = JSON.stringify(resp?.inspect || {}, null, 2)
  loading.value = false
}

function onError() {
  ElMessage.error('上传失败，请重试')
  loading.value = false
}

function onProgress() {
  // 一旦开始上传/服务器处理，展示加载
  loading.value = true
}
</script>


