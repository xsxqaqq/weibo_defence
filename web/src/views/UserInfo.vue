<template>
  <el-card>
    <template #header>用户信息</template>
    <el-form label-width="72px" @submit.prevent>
      <el-form-item label="用户ID">
        <el-input v-model="userId" placeholder="请输入用户ID" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="fetchUser">查询</el-button>
        <el-button @click="clearUser" :loading="clearing" style="margin-left:8px">清空当前</el-button>
      </el-form-item>
    </el-form>

    <el-descriptions v-if="user" title="用户信息" :column="1" border>
      <el-descriptions-item v-for="(val, key) in user" :key="key" :label="key as string">
        {{ format(val) }}
      </el-descriptions-item>
    </el-descriptions>
  </el-card>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { http } from '../api/http'
import { ElMessage } from 'element-plus'

const userId = ref('')
const loading = ref(false)
const clearing = ref(false)
const user = ref<Record<string, any> | null>(null)

function format(v: any) {
  if (v == null) return ''
  if (typeof v === 'object') return JSON.stringify(v)
  return String(v)
}

async function fetchUser() {
  loading.value = true
  try {
    const { data } = await http.post('/user_info', { id: userId.value })
    user.value = data || {}
    ElMessage.success('查询完成')
  } finally {
    loading.value = false
  }
}

async function clearUser() {
  clearing.value = true
  try {
    await http.post('/clear_user')
    user.value = null
    userId.value = ''
    ElMessage.success('已清空当前用户')
  } finally {
    clearing.value = false
  }
}
</script>


