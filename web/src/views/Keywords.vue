<template>
  <el-card>
    <template #header>关键词分析（基于爬取内容）</template>
    <el-button type="primary" :loading="loading" @click="load">刷新</el-button>

    <div style="margin-top:12px">
      <div class="section">
        <div class="section-title">TOP 3</div>
        <el-space wrap>
          <el-tag v-for="k in top3" :key="k" type="success" effect="light">{{ k }}</el-tag>
        </el-space>
      </div>

      <div class="section">
        <div class="section-title">Top {{ getCnt }}</div>
        <el-space wrap>
          <el-tag v-for="k in topN" :key="k" type="primary" effect="plain">{{ k }}</el-tag>
        </el-space>
      </div>

      <div class="section">
        <div class="section-title">风险命中</div>
        <el-table v-if="riskHits.length" :data="riskHits">
          <el-table-column prop="type" label="类型" width="120" />
          <el-table-column prop="match" label="命中内容" />
        </el-table>
        <el-empty v-else description="未命中风险" />
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { http } from '../api/http'

const loading = ref(false)
const top3 = ref<string[]>([])
const topN = ref<string[]>([])
const getCnt = ref(0)
const riskHits = ref<{ type: string; match: string }[]>([])

async function load() {
  loading.value = true
  try {
    const { data } = await http.get('/keywords')
    if (data?.empty) {
      top3.value = []
      topN.value = []
      getCnt.value = 0
      riskHits.value = []
      return
    }
    // 后端返回结构参考 data_deal.get_keywords
    top3.value = data?.keywords_top || []
    topN.value = data?.keywords_top1 || []
    getCnt.value = data?.get_cnt || 0
    riskHits.value = data?.risk_hits || []
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.section { margin-top: 16px; }
.section-title { font-weight: 600; margin-bottom: 8px; color: #4f5f6f; }
</style>


