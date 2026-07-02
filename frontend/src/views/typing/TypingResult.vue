<template>
  <div class="result-page">
    <div class="result-container">
      <!-- 返回导航 -->
      <div class="back-nav">
        <button class="back-btn" @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回打字
        </button>
        <h1 class="page-title">
          <span class="trophy-icon">🏆</span>
          练习结果
        </h1>
      </div>

      <!-- 基础统计 -->
      <div class="stats-section">
        <div class="stat-card">
          <div class="stat-value">{{ stats.wpm }}</div>
          <div class="stat-label">WPM (每分钟字数)</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ stats.accuracy }}%</div>
          <div class="stat-label">准确率</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ formatTime(stats.duration) }}</div>
          <div class="stat-label">用时</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ stats.error_count }}</div>
          <div class="stat-label">错误次数</div>
        </div>
      </div>

      <!-- 错误字符列表 -->
      <div v-if="stats.error_chars && stats.error_chars.length > 0" class="error-section">
        <h3>错误字符统计</h3>
        <div class="error-list">
          <span
            v-for="(error, index) in stats.error_chars.slice(0, 10)"
            :key="index"
            class="error-tag"
          >
            {{ error.char }} ({{ error.count }}次)
          </span>
        </div>
      </div>

      <!-- 操作按钮区 -->
      <div class="main-actions">
        <button class="btn btn-primary" @click="handleReplay">
          <el-icon><Refresh /></el-icon>
          再来一次
        </button>
        <button
          v-if="!showAiAnalysis && !showGeneratedExercise"
          class="btn btn-secondary ai-btn"
          @click="handleAiAnalysis"
          :disabled="aiAnalyzing"
        >
          <el-icon><Cpu /></el-icon>
          AI 分析
        </button>
        <button
          v-if="aiAnalysis && !showGeneratedExercise"
          class="btn btn-secondary exercise-btn"
          @click="handleGenerateExercise"
          :disabled="generatingExercise"
        >
          <el-icon><EditPen /></el-icon>
          生成针对性练习
        </button>
        <button class="btn btn-outline" @click="goBackToList">
          <el-icon><Document /></el-icon>
          文章列表
        </button>
      </div>

      <!-- 成绩提交状态提示 -->
      <div class="submit-status" :class="{ success: submitSuccess, warning: !submitSuccess }">
        <el-icon v-if="submitSuccess"><CircleCheckFilled /></el-icon>
        <el-icon v-else><WarningFilled /></el-icon>
        <span v-if="submitSuccess">成绩已同步到 AI 教练中心，前往查看 <a @click="goToAiLab" class="link">AI 实验室</a></span>
        <span v-else>成绩暂存本地，网络恢复后将自动同步</span>
      </div>

      <!-- AI 分析区域 -->
      <div v-if="showAiAnalysis" class="ai-section">
        <div v-if="aiAnalyzing" class="ai-analyzing">
          <el-icon class="loading-icon"><Loading /></el-icon>
          <span>AI 正在分析你的打字表现...</span>
        </div>

        <div v-else-if="aiAnalysis" class="ai-analysis-result">
          <!-- 总体评价 -->
          <div class="analysis-card">
            <div class="analysis-header">
              <el-icon><InfoFilled /></el-icon>
              <span>总体评价</span>
            </div>
            <p class="analysis-summary">{{ aiAnalysis.summary }}</p>
          </div>

          <!-- 优势列表 -->
          <div class="analysis-card">
            <div class="analysis-header">
              <el-icon><CircleCheckFilled /></el-icon>
              <span>优势</span>
            </div>
            <ul class="analysis-list">
              <li v-for="(item, index) in aiAnalysis.strengths" :key="index">
                <span class="list-bullet">✓</span> {{ item }}
              </li>
            </ul>
          </div>

          <!-- 待改进列表 -->
          <div class="analysis-card">
            <div class="analysis-header">
              <el-icon><EditPen /></el-icon>
              <span>待改进</span>
            </div>
            <ul class="analysis-list">
              <li v-for="(item, index) in aiAnalysis.weaknesses" :key="index">
                <span class="list-bullet">✗</span> {{ item }}
              </li>
            </ul>
          </div>

          <!-- 建议列表 -->
          <div class="analysis-card">
            <div class="analysis-header">
              <el-icon><Aim /></el-icon>
              <span>改进建议</span>
            </div>
            <ul class="analysis-list suggestions">
              <li v-for="(item, index) in aiAnalysis.suggestions" :key="index">
                <span class="list-bullet">{{ index + 1 }}</span> {{ item }}
              </li>
            </ul>
          </div>

          <!-- 详细报告 -->
          <div v-if="aiAnalysis.detailed_report" class="analysis-card">
            <div class="analysis-header">
              <el-icon><Document /></el-icon>
              <span>详细报告</span>
            </div>
            <p class="detailed-report">{{ aiAnalysis.detailed_report }}</p>
          </div>
        </div>
      </div>

      <!-- 生成练习区域 -->
      <div v-if="showGeneratedExercise" class="exercise-section">
        <div v-if="generatingExercise" class="exercise-loading">
          <el-icon class="loading-icon"><Loading /></el-icon>
          <span>正在为你生成针对性练习文章...</span>
        </div>
        <div v-else-if="generatedExercise" class="exercise-result">
          <h3>针对性练习文章</h3>
          <p class="exercise-text">{{ generatedExercise }}</p>
          <div class="exercise-actions">
            <button class="btn btn-primary" @click="startExercise">
              <el-icon><EditPen /></el-icon>
              开始练习
            </button>
            <button class="btn btn-outline" @click="openSaveDialog">
              <el-icon><Document /></el-icon>
              保存到文章库
            </button>
          </div>
        </div>
      </div>

      <!-- 保存到文章库弹窗 -->
      <el-dialog
        v-model="showSaveDialog"
        title="保存到文章库"
        width="500px"
        :close-on-click-modal="false"
      >
        <el-form :model="saveForm" label-width="80px">
          <el-form-item label="标题">
            <el-input v-model="saveForm.title" placeholder="请输入文章标题" maxlength="30" show-word-limit />
          </el-form-item>
          <el-form-item label="语言">
            <el-radio-group v-model="saveForm.lang">
              <el-radio value="cn">中文</el-radio>
              <el-radio value="en">英文</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="难度">
            <el-select v-model="saveForm.difficulty" placeholder="选择难度">
              <el-option label="简单" value="easy" />
              <el-option label="中等" value="medium" />
              <el-option label="困难" value="hard" />
            </el-select>
          </el-form-item>
          <el-form-item label="内容预览">
            <div class="save-content-preview">
              {{ generatedExercise?.slice(0, 150) }}{{ generatedExercise && generatedExercise.length > 150 ? '...' : '' }}
            </div>
          </el-form-item>
          <div v-if="saveForm.content" class="char-count-info">
            共 {{ getCharCount(saveForm.content, saveForm.lang) }} 字
          </div>
        </el-form>
        <template #footer>
          <el-button @click="showSaveDialog = false">取消</el-button>
          <el-button type="primary" :loading="saving" @click="confirmSaveArticle">保存</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  Loading,
  ArrowLeft,
  Refresh,
  EditPen,
  Aim,
  Document,
  Cpu,
  InfoFilled,
  CircleCheckFilled,
  WarningFilled
} from '@element-plus/icons-vue'
import { api } from '@/api'
import { ElMessage } from 'element-plus'
import { useLocalStorage } from '@/composables/storage/useStorage'
import { sanitizeTitle, sanitizeContent, countValidChars } from '@/utils/sanitize'

const router = useRouter()
const route = useRoute()

// 与文章库共用同一个 localStorage 键
const STORAGE_KEY = 'typing_custom_articles'
const customStorage = useLocalStorage(STORAGE_KEY)

// 结果数据
const stats = ref({
  wpm: 0,
  accuracy: 0,
  duration: 0,
  error_count: 0,
  error_chars: [],
  total_chars: 0,
  correct_chars: 0,
  test_type: 'cn'
})

// 文章信息
const articleId = ref(null)
const practiceType = ref('general')

// 成绩提交状态
const submitSuccess = ref(false)

/**
 * 加载成绩提交状态
 * @description 从 sessionStorage 读取提交状态，显示给用户
 */
const loadSubmitStatus = () => {
  try {
    const saved = sessionStorage.getItem('typing_submit_status')
    if (saved) {
      const status = JSON.parse(saved)
      submitSuccess.value = !!status.success
    }
  } catch {
    submitSuccess.value = false
  }
}

// AI 分析状态
const aiAnalyzing = ref(false)
const aiAnalysis = ref(null)
const showAiAnalysis = ref(false)

// 生成练习状态
const generatingExercise = ref(false)
const generatedExercise = ref(null)
const showGeneratedExercise = ref(false)

// 保存到文章库相关状态
const showSaveDialog = ref(false)
const saving = ref(false)
const saveForm = reactive({
  title: '',
  content: '',
  lang: 'cn',
  difficulty: 'medium'
})

/**
 * 从 sessionStorage 加载练习结果数据
 * @description 打字完成后，数据通过 sessionStorage 传递到结果页
 */
const loadResultData = () => {
  try {
    const saved = sessionStorage.getItem('typing_result')
    if (saved) {
      const data = JSON.parse(saved)
      stats.value = data.stats || stats.value
      articleId.value = data.articleId || null
      practiceType.value = data.practiceType || 'general'
    } else {
      // 没有数据时，提示并返回
      ElMessage.warning('未找到练习结果，请先完成练习')
      router.push('/typing')
    }
  } catch (err) {
    console.error('加载结果数据失败:', err)
    ElMessage.error('加载结果失败')
    router.push('/typing')
  }
}

/**
 * 格式化时间
 * @param {number} seconds - 秒数
 * @returns {string} 格式化后的时间字符串
 */
const formatTime = (seconds) => {
  if (!seconds) return '--'
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

/**
 * 获取 AI 配置
 * @returns {Object|null} AI 配置对象
 */
const getAiConfig = () => {
  try {
    const stored = localStorage.getItem('aiSettings')
    return stored ? JSON.parse(stored) : null
  } catch {
    return null
  }
}

/**
 * 执行 AI 分析
 */
const handleAiAnalysis = async () => {
  aiAnalyzing.value = true
  showAiAnalysis.value = true

  try {
    const aiConfig = getAiConfig()

    const requestData = {
      accuracy: Number(stats.value.accuracy),
      wpm: Number(stats.value.wpm),
      duration: Number(stats.value.duration || 0),
      total_chars: Number(stats.value.total_chars || 0),
      correct_chars: Number(stats.value.correct_chars || 0),
      error_count: Number(stats.value.error_count || 0),
      error_chars: Array.isArray(stats.value.error_chars) ? stats.value.error_chars : [],
      test_type: stats.value.test_type || 'cn',
      ai_config: aiConfig,
      article_id: articleId.value ? Number(articleId.value) : null,
      practice_type: practiceType.value || 'general'
    }

    const result = await api.ai.analyzeTyping(requestData)
    aiAnalysis.value = result
  } catch (error) {
    console.error('AI 分析失败:', error)
    let errorMsg = 'AI 分析失败，请检查 AI 设置或网络连接'
    if (error.response) {
      const detail = error.response.data?.detail
      if (detail) {
        if (Array.isArray(detail)) {
          errorMsg = '参数错误: ' + detail.map(d => d.msg || d.message).join('; ')
        } else {
          errorMsg = String(detail)
        }
      } else {
        errorMsg = `请求失败 (${error.response.status})`
      }
    } else if (error.code === 'ECONNABORTED') {
      errorMsg = '请求超时，本地大模型推理较慢，请耐心等待或检查模型配置'
    } else if (error.message) {
      errorMsg = error.message
    }
    ElMessage.error(errorMsg)
  } finally {
    aiAnalyzing.value = false
  }
}

/**
 * 生成针对性练习文章
 */
const handleGenerateExercise = async () => {
  generatingExercise.value = true
  showGeneratedExercise.value = true

  try {
    const mistakes = Array.isArray(stats.value.error_chars)
      ? stats.value.error_chars.map(e => e.char).filter(Boolean)
      : []
    const aiConfig = getAiConfig()

    const requestData = {
      mistakes: mistakes.length > 0 ? mistakes : ['的', '是', '在'],
      test_type: stats.value.test_type || 'cn',
      word_count: 150,
      ai_config: aiConfig,
      practice_type: practiceType.value || 'general'
    }

    const result = await api.ai.generateExerciseFromMistakes(requestData)
    generatedExercise.value = result.generated_text
  } catch (error) {
    console.error('生成练习失败:', error)
    let errorMsg = '生成练习失败，请检查 AI 设置或网络连接'
    if (error.response) {
      const detail = error.response.data?.detail
      if (detail) {
        if (Array.isArray(detail)) {
          errorMsg = '参数错误: ' + detail.map(d => d.msg || d.message).join('; ')
        } else {
          errorMsg = String(detail)
        }
      } else {
        errorMsg = `请求失败 (${error.response.status})`
      }
    } else if (error.code === 'ECONNABORTED') {
      errorMsg = '请求超时，本地大模型推理较慢，请耐心等待或检查模型配置'
    } else if (error.message) {
      errorMsg = error.message
    }
    ElMessage.error(errorMsg)
  } finally {
    generatingExercise.value = false
  }
}

/**
 * 开始练习生成的文章
 */
const startExercise = () => {
  sessionStorage.setItem('custom_exercise_text', generatedExercise.value)
  router.push('/typing')
}

/**
 * 返回打字页面（再来一次）
 */
const handleReplay = () => {
  // 保留 selected_article，直接跳回打字页
  router.push('/typing')
}

/**
 * 返回打字页面
 */
const goBack = () => {
  router.push('/typing')
}

/**
 * 跳转到文章列表
 */
const goBackToList = () => {
  router.push('/articles')
}

/**
 * 跳转到 AI 实验室
 */
const goToAiLab = () => {
  router.push('/ai-lab')
}

/**
 * 打开保存到文章库的对话框
 */
const openSaveDialog = () => {
  const testType = stats.value.test_type || practiceType.value
  const lang = testType === 'en' ? 'en' : 'cn'

  const errorCount = stats.value.error_count || 0
  let difficulty = 'medium'
  if (errorCount < 10) difficulty = 'easy'
  else if (errorCount > 30) difficulty = 'hard'

  const today = new Date()
  const dateStr = `${today.getMonth() + 1}-${today.getDate()}`
  const defaultTitle = `针对性练习 ${dateStr}`

  saveForm.title = defaultTitle
  saveForm.content = generatedExercise.value || ''
  saveForm.lang = lang
  saveForm.difficulty = difficulty
  showSaveDialog.value = true
}

/**
 * 计算文章字符数
 */
const getCharCount = (content, lang) => {
  return countValidChars(content, lang)
}

/**
 * 确认保存到文章库
 */
const confirmSaveArticle = () => {
  const titleResult = sanitizeTitle(saveForm.title)
  if (!titleResult.success) {
    ElMessage.error(titleResult.error || '标题无效')
    return
  }

  const contentResult = sanitizeContent(
    saveForm.content,
    saveForm.lang,
    5000,
    10
  )
  if (!contentResult.success) {
    ElMessage.error(contentResult.error || '内容无效')
    return
  }

  saving.value = true
  try {
    const customItem = {
      id: customStorage.generateId(),
      title: titleResult.text,
      content: contentResult.text,
      lang: saveForm.lang,
      difficulty: saveForm.difficulty,
      char_count: contentResult.validCount,
      createdAt: Date.now()
    }

    if (customStorage.save(customItem)) {
      ElMessage.success('已保存到文章库')
      showSaveDialog.value = false
    } else {
      ElMessage.error('保存失败，可能是存储空间不足')
    }
  } catch (err) {
    console.error('保存文章失败:', err)
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadResultData()
  loadSubmitStatus()
})
</script>

<style scoped>
.result-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #EFF6FF 0%, #F0FDFA 50%, #F5F3FF 100%);
  padding: 24px;
}

.result-container {
  max-width: 800px;
  margin: 0 auto;
}

/* 返回导航 */
.back-nav {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background-color: #FFFFFF;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  color: #374151;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.back-btn:hover {
  background-color: #F9FAFB;
  border-color: #3B82F6;
  color: #3B82F6;
}

.page-title {
  flex: 1;
  font-size: 28px;
  font-weight: 700;
  color: #111827;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.trophy-icon {
  font-size: 32px;
}

/* 统计区域 */
.stats-section {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background-color: #FFFFFF;
  border-radius: 16px;
  padding: 24px 16px;
  text-align: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #3B82F6;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 13px;
  color: #6B7280;
}

/* 错误字符区域 */
.error-section {
  background-color: #FFFFFF;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.error-section h3 {
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 16px 0;
}

.error-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.error-tag {
  background-color: #FEF2F2;
  color: #DC2626;
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
}

/* 操作按钮区 */
.main-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.btn {
  padding: 12px 24px;
  border-radius: 10px;
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  border: none;
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-primary {
  background: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(59, 130, 246, 0.4);
}

.btn-secondary {
  background-color: #F3F4F6;
  color: #374151;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #E5E7EB;
}

.btn-outline {
  background-color: #FFFFFF;
  border: 1px solid #D1D5DB;
  color: #374151;
}

.btn-outline:hover {
  background-color: #F9FAFB;
  border-color: #9CA3AF;
}

.ai-btn {
  background: linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3);
}

.ai-btn:hover:not(:disabled) {
  box-shadow: 0 6px 16px rgba(139, 92, 246, 0.4);
}

.exercise-btn {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.exercise-btn:hover:not(:disabled) {
  box-shadow: 0 6px 16px rgba(16, 185, 129, 0.4);
}

/* 成绩提交状态提示 */
.submit-status {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 20px;
  border-radius: 12px;
  font-size: 14px;
  margin-bottom: 24px;
}

.submit-status.success {
  background-color: #ECFDF5;
  color: #059669;
  border: 1px solid #A7F3D0;
}

.submit-status.warning {
  background-color: #FFFBEB;
  color: #D97706;
  border: 1px solid #FDE68A;
}

.submit-status .el-icon {
  font-size: 18px;
  flex-shrink: 0;
}

.submit-status .link {
  color: #2563EB;
  text-decoration: underline;
  cursor: pointer;
  font-weight: 500;
}

.submit-status .link:hover {
  color: #1D4ED8;
}

/* AI 分析区域 */
.ai-section {
  margin-bottom: 24px;
}

.ai-analyzing {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 40px;
  background-color: #FFFFFF;
  border-radius: 16px;
  font-size: 16px;
  color: #3B82F6;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.loading-icon {
  animation: rotate 1s linear infinite;
  font-size: 24px;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.analysis-card {
  background-color: #FFFFFF;
  border-radius: 16px;
  padding: 20px 24px;
  margin-bottom: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.analysis-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
  font-size: 16px;
  color: #111827;
  margin-bottom: 12px;
}

.analysis-summary {
  color: #374151;
  line-height: 1.7;
  margin: 0;
  font-size: 15px;
}

.analysis-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.analysis-list li {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid #F3F4F6;
  color: #374151;
  font-size: 14px;
  line-height: 1.6;
}

.analysis-list li:last-child {
  border-bottom: none;
}

.list-bullet {
  flex-shrink: 0;
  font-weight: 600;
  color: #10B981;
}

.analysis-list li:nth-child(2) .list-bullet {
  color: #EF4444;
}

.analysis-list.suggestions .list-bullet {
  background-color: #3B82F6;
  color: white;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  margin-top: 2px;
}

.detailed-report {
  color: #4B5563;
  line-height: 1.9;
  font-size: 14px;
  margin: 0;
}

/* 生成练习区域 */
.exercise-section {
  margin-bottom: 24px;
}

.exercise-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 40px;
  background-color: #FFFFFF;
  border-radius: 16px;
  font-size: 16px;
  color: #10B981;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.exercise-result {
  background-color: #FFFFFF;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.exercise-result h3 {
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 16px 0;
}

.exercise-text {
  background-color: #F9FAFB;
  border-radius: 12px;
  padding: 20px;
  color: #374151;
  line-height: 1.9;
  font-size: 15px;
  margin-bottom: 20px;
  max-height: 250px;
  overflow-y: auto;
  white-space: pre-wrap;
  border: 1px solid #E5E7EB;
}

.exercise-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.save-content-preview {
  background-color: #F9FAFB;
  border-radius: 8px;
  padding: 12px;
  color: #4B5563;
  font-size: 13px;
  line-height: 1.7;
  max-height: 120px;
  overflow-y: auto;
  white-space: pre-wrap;
}

.char-count-info {
  text-align: right;
  color: #9CA3AF;
  font-size: 0.8125rem;
  margin-top: -12px;
  margin-bottom: 10px;
}

/* 响应式 */
@media (max-width: 768px) {
  .result-page {
    padding: 16px;
  }

  .stats-section {
    grid-template-columns: repeat(2, 1fr);
  }

  .stat-value {
    font-size: 24px;
  }

  .page-title {
    font-size: 22px;
  }

  .back-nav {
    flex-wrap: wrap;
  }

  .main-actions {
    flex-direction: column;
  }

  .btn {
    width: 100%;
    justify-content: center;
  }
}
</style>
