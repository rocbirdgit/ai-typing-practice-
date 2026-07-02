<template>
  <div class="rankings-page">
    <h2 class="page-title">
      <el-icon class="title-icon"><Trophy /></el-icon>
      排行榜
    </h2>
    
    <el-tabs v-model="activeTab" type="card" class="rank-tabs">
      <el-tab-pane label="竞赛排行" name="competition"></el-tab-pane>
      <el-tab-pane label="今日中文" name="today-cn"></el-tab-pane>
      <el-tab-pane label="今日英文" name="today-en"></el-tab-pane>
      <el-tab-pane label="近七日中文" name="week-cn"></el-tab-pane>
      <el-tab-pane label="近七日英文" name="week-en"></el-tab-pane>
    </el-tabs>

    <el-card class="ranking-card">
      <template v-if="rankings.length > 0">
        <div class="ranking-list">
          <div v-for="(item, index) in rankings" :key="index" class="ranking-item">
            <span :class="['rank', { gold: index === 0, silver: index === 1, bronze: index === 2 }]">
              {{ index + 1 }}
            </span>
            <div class="user-info">
              <el-avatar v-if="item.user?.avatar_url" :src="item.user.avatar_url" :size="40" />
              <el-avatar v-else :size="40">{{ (item.user?.nickname || 'U').charAt(0) }}</el-avatar>
              <span class="user-name">{{ item.user?.nickname || '匿名用户' }}</span>
            </div>
            <div class="stats">
              <span class="wpm">{{ item.wpm }} WPM</span>
              <span class="accuracy">{{ item.accuracy }}%</span>
            </div>
            <span class="date">{{ formatDate(item.created_at) }}</span>
          </div>
        </div>
      </template>
      <div v-else class="empty-state">
        <el-icon :size="64" class="empty-icon"><Trophy /></el-icon>
        <p>暂无竞赛数据</p>
        <p class="empty-tip">快去参加一场打字竞赛吧！</p>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { Trophy } from '@element-plus/icons-vue'
import { api } from '@/api'

const activeTab = ref('competition')
const rankings = ref([])

/**
 * 加载排行榜数据
 * @description 根据当前选中的标签加载对应类型的排行榜
 */
const loadRankings = async () => {
  try {
    if (activeTab.value === 'competition') {
      rankings.value = await api.typing.getCompetitionRankings(10)
    } else {
      const [type, lang] = activeTab.value.split('-')
      if (type === 'today') {
        rankings.value = await api.typing.getTodayRankings(lang)
      } else {
        rankings.value = await api.typing.getWeekRankings(lang)
      }
    }
  } catch (error) {
    console.error('加载排行榜失败:', error)
    rankings.value = []
  }
}

/**
 * 格式化日期
 * @param {string} dateStr - 日期字符串
 * @returns {string} 格式化后的日期
 */
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

onMounted(loadRankings)
watch(activeTab, loadRankings)
</script>

<style scoped>
.rankings-page {
  max-width: 800px;
  margin: 0 auto;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: #111827;
  margin: 0 0 24px 0;
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-icon {
  color: #f59e0b;
  font-size: 32px;
}

.rank-tabs {
  margin-bottom: 24px;
}

.ranking-card {
  border-radius: 16px;
}

.ranking-list {
  display: flex;
  flex-direction: column;
}

.ranking-item {
  display: flex;
  align-items: center;
  padding: 16px;
  border-bottom: 1px solid #f3f4f6;
}

.ranking-item:last-child {
  border-bottom: none;
}

.rank {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  margin-right: 16px;
  flex-shrink: 0;
}

.rank.gold {
  background: linear-gradient(135deg, #fcd34d 0%, #f59e0b 100%);
  color: #ffffff;
}

.rank.silver {
  background: linear-gradient(135deg, #e5e7eb 0%, #9ca3af 100%);
  color: #ffffff;
}

.rank.bronze {
  background: linear-gradient(135deg, #fdba74 0%, #ea580c 100%);
  color: #ffffff;
}

.user-info {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-name {
  font-weight: 500;
  color: #111827;
}

.stats {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  margin-right: 24px;
}

.wpm {
  font-weight: bold;
  color: #667eea;
  font-size: 16px;
}

.accuracy {
  color: #10b981;
  font-size: 13px;
}

.date {
  color: #999;
  font-size: 14px;
  width: 100px;
  text-align: right;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60px 20px;
  color: #9ca3af;
}

.empty-icon {
  margin-bottom: 16px;
  color: #e5e7eb;
}

.empty-state p {
  margin: 4px 0;
}

.empty-tip {
  font-size: 14px;
  color: #d1d5db;
}
</style>