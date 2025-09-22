<template>
  <div class="login">
    <el-card class="card">
      <template #header>登录</template>
      <el-form label-width="72px" @submit.prevent>
        <el-form-item label="用户名">
          <el-input v-model="adminName" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="adminPwd" type="password" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="onSubmit">登录</el-button>
        </el-form-item>
        <div v-if="error" class="err">{{ error }}</div>
      </el-form>
    </el-card>
  </div>
  </template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const adminName = ref('')
const adminPwd = ref('')
const error = ref('')
const loading = ref(false)
const router = useRouter()
const auth = useAuthStore()

async function onSubmit() {
  error.value = ''
  loading.value = true
  try {
    const ok = await auth.login(adminName.value, adminPwd.value)
    if (ok) router.push('/hot')
    else error.value = '用户名或密码错误'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login { max-width: 420px; margin: 120px auto; padding: 0 12px; }
.card { box-shadow: 0 6px 20px rgba(0,0,0,.06); }
.err { color: #d33; text-align: center; }
</style>


