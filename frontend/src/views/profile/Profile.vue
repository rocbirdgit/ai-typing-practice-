<template>
  <div class="profile-page">
    <el-card class="profile-header">
      <div class="user-info">
        <div class="avatar-large">游</div>
        <div class="user-details">
          <h2>游客用户</h2>
          <p>当前为游客模式，成绩不会持久化保存</p>
        </div>
      </div>
    </el-card>

    <el-tabs v-model="activeTab" type="card" class="profile-tabs">
      <el-tab-pane label="我的成绩" name="scores">
        <div v-if="scores.length > 0" class="scores-list">
          <div v-for="(item, index) in scores" :key="index" class="score-item">
            <span class="score-wpm">{{ item.wpm }} WPM</span>
            <span class="score-accuracy">{{ item.accuracy }}%</span>
            <span class="score-date">{{ formatDate(item.created_at) }}</span>
          </div>
        </div>
        <p v-else class="empty-hint">暂无成绩记录</p>
      </el-tab-pane>
      <el-tab-pane label="错题本" name="mistakes">
        <div v-if="mistakes.length > 0" class="mistake-list">
          <el-tag v-for="mistake in mistakes" :key="mistake.id" class="mistake-item">
            <span class="mistake-word">{{ mistake.wrong_word }}</span>
            <span class="mistake-count">错误 {{ mistake.count }} 次</span>
          </el-tag>
        </div>
        <p v-else class="empty-hint">暂无错题记录</p>
      </el-tab-pane>
      <el-tab-pane label="统计分析" name="stats">
        <div class="stats-grid">
          <el-card class="stat-card">
            <span class="stat-value">{{ totalTests }}</span>
            <span class="stat-label">测试次数</span>
          </el-card>
          <el-card class="stat-card">
            <span class="stat-value">{{ avgWPM }}</span>
            <span class="stat-label">平均WPM</span>
          </el-card>
          <el-card class="stat-card">
            <span class="stat-value">{{ avgAccuracy }}%</span>
            <span class="stat-label">平均正确率</span>
          </el-card>
          <el-card class="stat-card">
            <span class="stat-value">{{ bestWPM }}</span>
            <span class="stat-label">最高WPM</span>
          </el-card>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/api'

const activeTab = ref('scores')
const scores = ref([])
const mistakes = ref([])

const totalTests = computed(() => scores.value.length)
const avgWPM = computed(() => {
  if (scores.value.length === 0) return 0
  return Math.round(scores.value.reduce((sum, s) => sum + s.wpm, 0) / scores.value.length)
})
const avgAccuracy = computed(() => {
  if (scores.value.length === 0) return 0
  return Math.round(scores.value.reduce((sum, s) => sum + s.accuracy, 0) / scores.value.length)
})
const bestWPM = computed(() => {
  if (scores.value.length === 0) return 0
  return Math.max(...scores.value.map(s => s.wpm))
})

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

const loadScores = async () => {
  try {
    const result = await api.typing.getUserScores(0, { page: 1, page_size: 20 })
    scores.value = result.items
  } catch (error) {
    console.error('加载成绩失败')
  }
}

const loadMistakes = async () => {
  try {
    mistakes.value = await api.typing.getMistakes()
  } catch (error) {
    console.error('加载错题失败')
  }
}

onMounted(() => {
  loadScores()
  loadMistakes()
})
</script>

<style scoped>
.profile-page {
  max-width: 800px;
  margin: 0 auto;
}

.profile-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 20px;
  padding: 32px;
  color: white;
  margin-bottom: 24px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 24px;
}

.avatar-large {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background-color: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  font-weight: bold;
}

.user-details h2 {
  font-size: 24px;
  margin-bottom: 8px;
}

.user-details p {
  opacity: 0.9;
  margin-bottom: 4px;
}

.profile-tabs {
  margin-bottom: 24px;
}

.scores-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.score-item {
  display: flex;
  align-items: center;
  padding: 12px;
  background-color: #f8f9fa;
  border-radius: 8px;
}

.score-wpm {
  font-size: 24px;
  font-weight: bold;
  color: #667eea;
  margin-right: 24px;
}

.score-accuracy {
  color: #10b981;
  margin-right: auto;
}

.score-date {
  color: #999;
}

.empty-hint {
  text-align: center;
  color: #999;
  padding: 40px;
}

.mistake-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.mistake-item {
  background-color: #fef3c7;
  border: none;
  display: flex;
  align-items: center;
  gap: 8px;
}

.mistake-word {
  font-size: 18px;
  font-weight: bold;
}

.mistake-count {
  font-size: 14px;
  color: #666;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 32px;
  font-weight: bold;
  color: #667eea;
}

.stat-label {
  font-size: 14px;
  color: #666;
}
</style>
