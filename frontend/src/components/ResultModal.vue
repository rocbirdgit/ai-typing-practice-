<template>
  <div v-if="show" class="result-modal-overlay" @click.self="$emit('close')">
    <div class="result-modal">
      <div class="result-header">
        <div class="trophy-icon">🏆</div>
        <h2>测试结果</h2>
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

      <!-- AI 分析区域 -->
      <div v-if="showAiAnalysis" class="ai-section">
        <div v-if="aiAnalyzing" class="ai-analyzing">
          <el-icon class="loading-icon"><Loading /></el-icon>
          <span>AI 正在分析...</span>
        </div>
        
        <div v-else-if="aiAnalysis" class="ai-analysis-result">
          <!-- 总体评价 -->
          <div class="analysis-card">
            <div class="analysis-header">
              <el-icon><Lightbulb /></el-icon>
              <span>总体评价</span>
            </div>
            <p class="analysis-summary">{{ aiAnalysis.summary }}</p>
          </div>
          
          <!-- 优势列表 -->
          <div class="analysis-card">
            <div class="analysis-header">
              <el-icon><ThumbsUp /></el-icon>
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
          <span>正在生成练习文章...</span>
        </div>
        <div v-else-if="generatedExercise" class="exercise-result">
          <h3>针对性练习文章</h3>
          <p class="exercise-text">{{ generatedExercise }}</p>
          <div class="exercise-actions">
            <button class="btn btn-primary" @click="startExercise">开始练习</button>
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
            <div class="save-content-preview">{{ generatedExercise?.slice(0, 150) }}{{ generatedExercise && generatedExercise.length > 150 ? '...' : '' }}</div>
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

      <!-- 操作按钮 -->
      <div class="result-actions">
        <button 
          v-if="!showAiAnalysis" 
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
        
        <button 
          v-if="showAiAnalysis || showGeneratedExercise" 
          class="btn btn-secondary" 
          @click="resetView"
        >
          返回结果
        </button>
        
        <button class="btn btn-primary" @click="$emit('replay')">再来一次</button>
        <button class="btn btn-outline" @click="$emit('close')">关闭</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { Loading, InfoFilled, SuccessFilled, EditPen, Aim, Document, Cpu } from '@element-plus/icons-vue'
import { api } from '@/api'
import { ElMessage } from 'element-plus';
import { useLocalStorage } from '@/composables/storage/useStorage'
import { sanitizeTitle, sanitizeContent, countValidChars } from '@/utils/sanitize'

const router = useRouter()

// 与文章库共用同一个 localStorage 键
const STORAGE_KEY = 'typing_custom_articles'
const customStorage = useLocalStorage(STORAGE_KEY)

const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  stats: {
    type: Object,
    default: () => ({
      wpm: 0,
      accuracy: 0,
      duration: 0,
      error_count: 0,
      error_chars: [],
      total_chars: 0,
      correct_chars: 0,
      test_type: 'cn'
    })
  },
  articleId: {
    type: Number,
    default: null
  },
  practiceType: {
    type: String,
    default: 'general'
  }
})

defineEmits(['close', 'replay', 'leave'])

const aiAnalyzing = ref(false)
const aiAnalysis = ref(null)
const showAiAnalysis = ref(false)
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

const formatTime = (seconds) => {
  if (!seconds) return '--'
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

const getAiConfig = () => {
  try {
    const stored = localStorage.getItem('aiSettings')
    return stored ? JSON.parse(stored) : null
  } catch {
    return null
  }
}

const handleAiAnalysis = async () => {
  aiAnalyzing.value = true
  showAiAnalysis.value = true

  try {
    const aiConfig = getAiConfig()

    const requestData = {
      accuracy: Number(props.stats.accuracy),
      wpm: Number(props.stats.wpm),
      duration: Number(props.stats.duration || 0),
      total_chars: Number(props.stats.total_chars || 0),
      correct_chars: Number(props.stats.correct_chars || 0),
      error_count: Number(props.stats.error_count || 0),
      error_chars: Array.isArray(props.stats.error_chars) ? props.stats.error_chars : [],
      test_type: props.stats.test_type || 'cn',
      ai_config: aiConfig,
      article_id: props.articleId ? Number(props.articleId) : null,
      practice_type: props.practiceType || 'general'
    }

    const result = await api.ai.analyzeTyping(requestData)
    aiAnalysis.value = result
  } catch (error) {
    console.error('AI 分析失败:', error)
    // 提取后端返回的具体错误信息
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

const handleGenerateExercise = async () => {
  generatingExercise.value = true
  showGeneratedExercise.value = true

  try {
    const mistakes = Array.isArray(props.stats.error_chars)
      ? props.stats.error_chars.map(e => e.char).filter(Boolean)
      : []
    const aiConfig = getAiConfig()

    const requestData = {
      mistakes: mistakes.length > 0 ? mistakes : ['的', '是', '在'],
      test_type: props.stats.test_type || 'cn',
      word_count: 150,
      ai_config: aiConfig,
      practice_type: props.practiceType || 'general'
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

const startExercise = () => {
  sessionStorage.setItem('custom_exercise_text', generatedExercise.value)
  router.push('/typing')
}

/**
 * 打开保存到文章库的对话框
 */
const openSaveDialog = () => {
  // 根据当前练习类型推断语言
  const testType = props.stats.test_type || props.practiceType
  const lang = testType === 'en' ? 'en' : 'cn'

  // 根据错字数量推断难度（错字越多难度越大）
  const errorCount = props.stats.error_count || 0
  let difficulty = 'medium'
  if (errorCount < 10) difficulty = 'easy'
  else if (errorCount > 30) difficulty = 'hard'

  // 默认标题使用当前日期和错误字符数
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
 * @description 中文字符数（不含空白），英文按单词数
 */
const getCharCount = (content, lang) => {
  return countValidChars(content, lang)
}

/**
 * 确认保存到文章库
 * @description 将 AI 生成的针对性练习文章保存到 localStorage，
 *              保存位置与文章库"新建文章"完全一致
 */
const confirmSaveArticle = () => {
  // 校验并过滤标题
  const titleResult = sanitizeTitle(saveForm.title)
  if (!titleResult.success) {
    ElMessage.error(titleResult.error || '标题无效')
    return
  }

  // 校验并过滤内容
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
    // 与文章库"保存并练习"完全一致的数据结构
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

const resetView = () => {
  showAiAnalysis.value = false
  showGeneratedExercise.value = false
  aiAnalysis.value = null
  generatedExercise.value = null
}
</script>

<style scoped>
.result-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
  padding: 20px;
}

.result-modal {
  background-color: #FFFFFF;
  border-radius: 20px;
  padding: 32px;
  max-width: 700px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.result-header {
  text-align: center;
  margin-bottom: 24px;
}

.trophy-icon {
  font-size: 48px;
  margin-bottom: 12px;
  animation: bounce 1s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.result-header h2 {
  font-size: 28px;
  font-weight: 700;
  color: #111827;
  margin: 0;
}

/* 统计区域 */
.stats-section {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background-color: #F9FAFB;
  border-radius: 12px;
  padding: 16px;
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #3B82F6;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  color: #6B7280;
}

/* 错误字符区域 */
.error-section {
  margin-bottom: 24px;
}

.error-section h3 {
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  margin-bottom: 12px;
}

.error-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.error-tag {
  background-color: #FEF2F2;
  color: #DC2626;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 13px;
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
  padding: 24px;
  background-color: #F0F9FF;
  border-radius: 12px;
}

.loading-icon {
  animation: rotate 1s linear infinite;
  color: #3B82F6;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.analysis-card {
  background-color: #F9FAFB;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
}

.analysis-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #111827;
  margin-bottom: 12px;
}

.analysis-summary {
  color: #374151;
  line-height: 1.6;
  margin: 0;
}

.analysis-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.analysis-list li {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 8px 0;
  border-bottom: 1px solid #E5E7EB;
  color: #374151;
  font-size: 14px;
}

.analysis-list li:last-child {
  border-bottom: none;
}

.list-bullet {
  flex-shrink: 0;
  font-weight: 600;
}

.analysis-list.suggestions .list-bullet {
  background-color: #3B82F6;
  color: white;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}

.detailed-report {
  color: #4B5563;
  line-height: 1.8;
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
  padding: 24px;
  background-color: #F0FDF4;
  border-radius: 12px;
}

.exercise-result h3 {
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  margin-bottom: 12px;
}

.exercise-text {
  background-color: #F9FAFB;
  border-radius: 12px;
  padding: 16px;
  color: #374151;
  line-height: 1.8;
  font-size: 14px;
  margin-bottom: 16px;
  max-height: 200px;
  overflow-y: auto;
  white-space: pre-wrap;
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

/* 操作按钮 */
.result-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.btn {
  padding: 12px 20px;
  border-radius: 8px;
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
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.btn-secondary {
  background-color: #F3F4F6;
  color: #374151;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #E5E7EB;
}

.btn-outline {
  background-color: transparent;
  border: 1px solid #D1D5DB;
  color: #374151;
}

.btn-outline:hover {
  background-color: #F3F4F6;
}

.ai-btn {
  background: linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%);
  color: white;
}

.ai-btn:hover:not(:disabled) {
  box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3);
}

.exercise-btn {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: white;
}

.exercise-btn:hover:not(:disabled) {
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}
</style>
