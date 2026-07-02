<template>
  <div class="ai-lab-page">
    <div class="container">
      <!-- 顶部导航 -->
      <DashboardHeader @open-settings="showSettings = true" />

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-container">
        <el-skeleton :rows="10" animated />
      </div>

      <!-- 主内容 -->
      <div v-else class="main-content">
        <!-- 综合能力卡片 + 趋势图 -->
        <StatsOverview
          :level="store.statsData.level"
          :level-name="store.statsData.levelName"
          :total-duration="store.statsData.totalDuration"
          :avg-wpm="store.statsData.avgWpm"
          :avg-accuracy="store.statsData.avgAccuracy"
          :total-practices="store.statsData.totalPractices"
          :latest-trend="store.statsData.latestTrend"
        />

        <!-- 五维能力雷达图 -->
        <RadarChart :radar="store.radarData" />

        <!-- AI 诊断与推荐 -->
        <AIDiagnosis
          :diagnosis="store.diagnosisData.diagnosis"
          :recommended-action="store.diagnosisData.recommendedAction"
          :top-strengths="store.diagnosisData.topStrengths"
          :top-weaknesses="store.diagnosisData.topWeaknesses"
          @action-click="handleStartPractice"
        />

        <!-- 四个快捷操作卡片 -->
        <QuickActions
          :has-completed-today="store.hasCompletedTodayChallenge"
          @generate-exercise="handleGenerateExercise"
          @daily-challenge="handleDailyChallenge"
          @mock-opponent="handleMockOpponent"
          @learning-path="handleLearningPath"
        />

        <!-- 底部错误词云 -->
        <WordCloud
          :data="store.wordcloud"
          @item-click="handleWordClick"
        />
      </div>
    </div>

    <!-- AI 设置抽屉 -->
    <AISettingsDrawer v-model="showSettings" />

    <!-- 每日挑战弹窗 -->
    <el-dialog
      v-model="showDailyChallenge"
      :title="dailyChallengeData.title || '每日挑战'"
      width="600px"
      :close-on-click-modal="false"
    >
      <div class="challenge-content">
        <p class="challenge-date">挑战日期：{{ dailyChallengeData.challenge_date }}</p>
        <div class="challenge-preview">
          {{ dailyChallengeData.content?.slice(0, 300) }}{{ dailyChallengeData.content?.length > 300 ? '...' : '' }}
        </div>
      </div>
      <template #footer>
        <el-button @click="showDailyChallenge = false">稍后挑战</el-button>
        <el-button type="primary" @click="startChallenge">
          立即开始挑战
        </el-button>
      </template>
    </el-dialog>

    <!-- 虚拟对手弹窗 -->
    <el-dialog
      v-model="showMockOpponent"
      title="选择对手难度"
      width="400px"
    >
      <div class="opponent-selection">
        <div
          v-for="diff in difficulties"
          :key="diff.value"
          class="difficulty-card"
          :class="diff.value"
          @click="selectOpponent(diff.value)"
        >
          <el-icon class="diff-icon">{{ diff.icon }}</el-icon>
          <span class="diff-name">{{ diff.name }}</span>
          <span class="diff-desc">{{ diff.desc }}</span>
        </div>
      </div>
    </el-dialog>

    <!-- 学习路径弹窗 -->
    <el-dialog
      v-model="showLearningPath"
      title="学习路径"
      width="700px"
    >
      <el-steps :active="currentStage" align-center>
        <el-step
          v-for="(stage, index) in store.learningPath.stages"
          :key="index"
          :title="stage.title"
        />
      </el-steps>
      
      <div class="learning-content" v-if="currentStageData">
        <h4>{{ currentStageData.title }}</h4>
        <p>{{ currentStageData.description }}</p>
        <div class="stage-articles">
          <span
            v-for="article in currentStageData.articles"
            :key="article.id"
            class="article-tag"
            @click="startStageArticle(article)"
          >
            {{ article.title }}
          </span>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="prevStage" :disabled="currentStage === 0">上一步</el-button>
        <el-button @click="nextStage" :disabled="currentStage >= store.learningPath.stages.length - 1">下一步</el-button>
        <el-button type="primary" @click="startStageArticle(currentStageData?.articles[0])">
          开始练习
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Trophy, UserFilled, Timer, Star } from '@element-plus/icons-vue'
import { useAiLabStore } from '@/stores/aiLab'
import DashboardHeader from './components/DashboardHeader.vue'
import StatsOverview from './components/StatsOverview.vue'
import RadarChart from './components/RadarChart.vue'
import AIDiagnosis from './components/AIDiagnosis.vue'
import QuickActions from './components/QuickActions.vue'
import WordCloud from './components/WordCloud.vue'
import AISettingsDrawer from './components/AISettingsDrawer.vue'

const router = useRouter()
const store = useAiLabStore()

// UI 状态
const loading = ref(true)
const showSettings = ref(false)
const showDailyChallenge = ref(false)
const showMockOpponent = ref(false)
const showLearningPath = ref(false)
const dailyChallengeData = ref({})
const currentStage = ref(0)

// 对手难度选项
const difficulties = [
  { value: 'bronze', name: '青铜', desc: '打字新手', icon: '🏅' },
  { value: 'silver', name: '白银', desc: '打字达人', icon: '🥈' },
  { value: 'gold', name: '黄金', desc: '打字大师', icon: '🥇' },
  { value: 'normal', name: '挑战', desc: '随机对手', icon: '⚔️' }
]

const currentStageData = computed(() => {
  return store.learningPath.stages[currentStage.value] || null
})

/**
 * 初始化数据
 */
const initData = async () => {
  loading.value = true
  try {
    await store.initData()
  } catch (error) {
    console.error('初始化数据失败:', error)
    ElMessage.error('加载数据失败，请刷新重试')
  } finally {
    loading.value = false
  }
}

/**
 * 开始练习
 */
const handleStartPractice = () => {
  router.push('/typing')
}

/**
 * 生成针对性练习
 */
const handleGenerateExercise = () => {
  ElMessage.info('请先完成一次打字练习，AI 将根据你的表现生成针对性练习')
  router.push('/typing')
}

/**
 * 每日挑战
 */
const handleDailyChallenge = async () => {
  try {
    const data = await store.generateDailyChallenge()
    dailyChallengeData.value = data
    showDailyChallenge.value = true
    
    if (data.already_completed) {
      ElMessage.info('今日挑战已完成，明天再来吧！')
    }
  } catch (error) {
    ElMessage.error('获取每日挑战失败')
  }
}

/**
 * 开始挑战
 */
const startChallenge = () => {
  if (dailyChallengeData.value.article_id) {
    sessionStorage.setItem('selected_article', JSON.stringify({
      id: dailyChallengeData.value.article_id,
      title: dailyChallengeData.value.title,
      content: dailyChallengeData.value.content,
      practice_type: 'daily_challenge'
    }))
    router.push('/typing')
  }
}

/**
 * 虚拟对手
 */
const handleMockOpponent = () => {
  showMockOpponent.value = true
}

/**
 * 选择对手难度
 */
const selectOpponent = async (difficulty) => {
  try {
    await store.fetchMockOpponent(difficulty)
    showMockOpponent.value = false
    ElMessage.success(`已生成对手: ${store.mockOpponent.opponent_name}`)
    // TODO: 跳转到竞赛页面或显示竞赛组件
    router.push('/competition')
  } catch (error) {
    ElMessage.error('生成对手失败')
  }
}

/**
 * 学习路径
 */
const handleLearningPath = () => {
  if (store.learningPath.stages.length === 0) {
    ElMessage.warning('暂无学习路径数据，请先完成几次练习')
    return
  }
  currentStage.value = 0
  showLearningPath.value = true
}

/**
 * 上一步
 */
const prevStage = () => {
  if (currentStage.value > 0) {
    currentStage.value--
  }
}

/**
 * 下一步
 */
const nextStage = () => {
  if (currentStage.value < store.learningPath.stages.length - 1) {
    currentStage.value++
  }
}

/**
 * 开始阶段文章练习
 */
const startStageArticle = (article) => {
  if (article) {
    showLearningPath.value = false
    router.push('/articles')
  }
}

/**
 * 点击词云中的字符
 */
const handleWordClick = (item) => {
  ElMessage.info(`针对 "${item.name}" 的练习将很快推出`)
}

onMounted(() => {
  initData()
})
</script>

<style scoped>
.ai-lab-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #EFF6FF 0%, #F0FDFA 50%, #F5F3FF 100%);
  padding: 24px;
}

.container {
  max-width: 1000px;
  margin: 0 auto;
}

.loading-container {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.main-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* 每日挑战弹窗 */
.challenge-content {
  padding: 16px 0;
}

.challenge-date {
  color: #6B7280;
  font-size: 14px;
  margin-bottom: 16px;
}

.challenge-preview {
  background: #F9FAFB;
  border-radius: 12px;
  padding: 20px;
  font-size: 15px;
  line-height: 1.8;
  color: #374151;
  max-height: 300px;
  overflow-y: auto;
  white-space: pre-wrap;
}

/* 虚拟对手弹窗 */
.opponent-selection {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  padding: 16px 0;
}

.difficulty-card {
  padding: 24px 16px;
  border-radius: 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.difficulty-card:hover {
  transform: translateY(-2px);
}

.difficulty-card.bronze {
  background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%);
}

.difficulty-card.silver {
  background: linear-gradient(135deg, #E5E7EB 0%, #D1D5DB 100%);
}

.difficulty-card.gold {
  background: linear-gradient(135deg, #FEF9C3 0%, #FDE047 100%);
}

.difficulty-card.normal {
  background: linear-gradient(135deg, #DBEAFE 0%, #93C5FD 100%);
}

.difficulty-card:hover {
  border-color: #3B82F6;
}

.diff-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.diff-name {
  display: block;
  font-size: 18px;
  font-weight: 600;
  color: #111827;
  margin-bottom: 4px;
}

.diff-desc {
  font-size: 13px;
  color: #6B7280;
}

/* 学习路径弹窗 */
.learning-content {
  padding: 24px 0;
}

.learning-content h4 {
  margin: 0 0 12px 0;
  font-size: 18px;
  color: #111827;
}

.learning-content p {
  margin: 0 0 20px 0;
  color: #6B7280;
  font-size: 14px;
}

.stage-articles {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.article-tag {
  background: #EFF6FF;
  color: #3B82F6;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.article-tag:hover {
  background: #DBEAFE;
}

@media (max-width: 768px) {
  .ai-lab-page {
    padding: 16px;
  }

  .opponent-selection {
    grid-template-columns: 1fr;
  }
}
</style>
