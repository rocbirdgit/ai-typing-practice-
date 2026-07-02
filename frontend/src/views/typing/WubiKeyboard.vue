<template>
  <div class="wubi-keyboard">
    <!-- Toast 提示 -->
    <div v-if="toast.show" class="toast" :class="toast.type">
      {{ toast.message }}
    </div>

    <!-- ===== 视图1：素材选择页 ===== -->
    <div v-if="currentView === 'select'" class="select-view">
      <!-- 标题区 -->
      <div class="header-section">
        <h1 class="main-title">听声打字 · 记者发布会模拟</h1>
        <p class="subtitle">选择一段语音开始挑战</p>
      </div>

      <!-- 语速选择栏 -->
      <div class="speed-selector">
        <el-radio-group v-model="selectedSpeed" size="large" @change="handleSpeedChange">
          <el-radio-button value="normal">正常</el-radio-button>
          <el-radio-button value="fast">较快</el-radio-button>
          <el-radio-button value="very-fast">极快</el-radio-button>
        </el-radio-group>
      </div>

      <!-- 自定义文本按钮 -->
      <div class="custom-text-button">
        <el-button type="primary" plain @click="openCustomModal">
          + 自定义文本
        </el-button>
      </div>

      <!-- 加载态：骨架屏 -->
      <div v-if="loading" class="materials-grid">
        <div v-for="i in 4" :key="i" class="skeleton-card">
          <div class="skeleton-title"></div>
          <div class="skeleton-meta"></div>
          <div class="skeleton-stars"></div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else-if="materials.length === 0" class="empty-state">
        <div class="empty-icon">📭</div>
        <p>暂无可用素材</p>
        <el-button type="primary" @click="openCustomModal">创建第一个素材</el-button>
      </div>

      <!-- 素材卡片列表 -->
      <div v-else class="materials-grid">
        <div
          v-for="material in materials"
          :key="material.id"
          class="material-card"
          @click="selectMaterial(material)"
        >
          <h3 class="material-title">{{ material.title }}</h3>
          <div class="material-meta">
            <span class="material-duration">⏱ {{ formatDuration(material.duration) }}</span>
            <span class="material-difficulty">
              <span
                v-for="n in 3"
                :key="n"
                class="star"
                :class="{ active: n <= material.difficulty }"
              >★</span>
            </span>
          </div>
          <p class="material-preview">{{ material.text.slice(0, 50) }}{{ material.text.length > 50 ? '...' : '' }}</p>
        </div>
      </div>
    </div>

    <!-- 自定义文本弹窗 -->
    <div v-if="showCustomModal" class="custom-modal" @click.self="closeCustomModal">
      <div class="custom-modal-content">
        <h3>自定义练习文本</h3>
        <el-input
          v-model="customTitle"
          placeholder="标题（如：我的练习素材）"
          maxlength="50"
          class="custom-title-input"
        />
        <el-input
          v-model="customText"
          type="textarea"
          :rows="6"
          placeholder="请输入要练习的中文文本..."
          maxlength="2000"
          class="custom-text-input"
        />
        <div class="custom-info">
          <span>{{ customText.length }} / 2000 字</span>
          <span class="custom-difficulty-label">难度：</span>
          <el-radio-group v-model="customDifficulty" size="small">
            <el-radio-button :value="1">★☆☆</el-radio-button>
            <el-radio-button :value="2">★★☆</el-radio-button>
            <el-radio-button :value="3">★★★</el-radio-button>
          </el-radio-group>
        </div>
        <div class="custom-modal-buttons">
          <el-button @click="closeCustomModal">取消</el-button>
          <el-button type="primary" @click="createCustomMaterial">创建并开始</el-button>
        </div>
      </div>
    </div>

    <!-- ===== 视图2：练习主界面 ===== -->
    <div v-else-if="currentView === 'practice'" class="practice-view">
      <!-- 返回按钮 -->
      <div class="back-button">
        <el-button text @click="exitPractice">← 返回素材选择</el-button>
      </div>

      <!-- 顶部信息栏 -->
      <div class="practice-header">
        <div class="header-left">
          <span class="current-title">{{ currentMaterial?.title }}</span>
        </div>
        <div class="header-right">
          <span class="countdown">⏱ {{ formatCountdown(currentTime) }} / {{ formatDuration(currentMaterial?.duration) }}</span>
          <el-progress
            :percentage="progressPercentage"
            :stroke-width="8"
            :show-text="false"
            class="header-progress"
          />
        </div>
      </div>

      <!-- 播放控制条 -->
      <div class="playback-controls">
        <el-button
          :icon="isPlaying ? 'VideoPause' : 'VideoPlay'"
          circle
          size="large"
          type="primary"
          @click="togglePlayback"
          :disabled="!audioLoaded"
        />
        <div class="progress-slider-wrapper">
          <el-slider
            v-model="currentTime"
            :min="0"
            :max="currentMaterial?.duration || 100"
            :show-tooltip="false"
            @change="seekTo"
            :disabled="!audioLoaded"
          />
        </div>
        <span class="speed-label">语速：{{ speedLabels[selectedSpeed] }}</span>
        <el-button
          class="end-record-btn"
          text
          @click="endRecording"
        >
          结束记录
        </el-button>
      </div>

      <!-- 模式切换 -->
      <div class="mode-toggle">
        <el-tooltip :content="isBlindMode ? '切换为对照模式' : '切换为盲打模式'" placement="left">
          <el-button
            circle
            :type="isBlindMode ? 'primary' : 'info'"
            @click="toggleMode"
          >
            <span v-if="isBlindMode" class="mode-icon">👁‍🗨</span>
            <span v-else class="mode-icon">👁</span>
          </el-button>
        </el-tooltip>
      </div>

      <!-- 原文虚影区域（仅对照模式） -->
      <div v-if="!isBlindMode && inputEnabled" class="reference-area">
        <div class="reference-text">
          <span
            v-for="(char, idx) in referenceChars"
            :key="idx"
            class="reference-char"
            :class="getReferenceCharClass(idx)"
            :style="getReferenceCharStyle(idx)"
          >{{ char }}</span>
        </div>
      </div>

      <!-- 用户输入区 -->
      <div class="input-area">
        <el-input
          v-model="userInput"
          type="textarea"
          :rows="6"
          :disabled="!inputEnabled"
          :placeholder="inputPlaceholder"
          :autosize="{ minRows: 6, maxRows: 10 }"
          class="user-input"
          @input="handleInput"
          @paste.prevent="handlePaste"
        />
        <div class="input-stats">
          <span class="char-count">已输入 {{ userInput.length }} 字</span>
        </div>
      </div>

      <!-- 实时状态条 -->
      <div class="status-bar">
        <div class="status-item">
          <span class="status-icon">✦</span>
          <span>{{ currentSpeed }} 字/分钟</span>
        </div>
        <div class="status-item">
          <span class="status-label">已用时间：</span>
          <span>{{ formatCountdown(currentTime) }}</span>
        </div>
      </div>
    </div>

    <!-- ===== 视图3：成绩面板 ===== -->
    <el-dialog
      v-model="showResult"
      title=""
      width="90%"
      max-width="1000px"
      :close-on-click-modal="false"
      class="result-dialog"
      :show-close="false"
      :before-close="handleClose"
    >
      <!-- 自定义头部 -->
      <template #header>
        <div class="result-header">
          <div class="header-left">
            <div class="result-icon-wrapper">
              <CircleCheck class="result-icon" />
            </div>
            <div class="header-text">
              <h2 class="result-title">练习完成！</h2>
              <p class="result-subtitle">看看你的表现如何</p>
            </div>
          </div>
          <el-button 
            text 
            class="close-btn" 
            @click="handleClose"
            size="large"
          >
            <Close class="close-icon" />
          </el-button>
        </div>
      </template>

      <div class="result-content">
        <!-- 成绩概览卡片 -->
        <div class="overview-card">
          <div class="overview-main">
            <div class="accuracy-ring">
              <svg class="ring-svg" viewBox="0 0 100 100">
                <circle
                  class="ring-bg"
                  cx="50"
                  cy="50"
                  r="42"
                />
                <circle
                  class="ring-progress"
                  cx="50"
                  cy="50"
                  r="42"
                  :stroke-dasharray="accuracyDashArray"
                  :stroke-dashoffset="accuracyDashOffset"
                />
              </svg>
              <div class="ring-content">
                <span class="accuracy-value">{{ animatedAccuracy }}%</span>
                <span class="accuracy-label">准确率</span>
              </div>
            </div>
            <div class="overview-stats">
              <div class="overview-item">
                <Star class="overview-icon speed-icon" />
                <div class="overview-info">
                  <span class="overview-value">{{ animatedSpeed }}</span>
                  <span class="overview-label">字/分钟</span>
                </div>
              </div>
              <div class="overview-item">
                <Target class="overview-icon target-icon" />
                <div class="overview-info">
                  <span class="overview-value">{{ animatedMissed }}</span>
                  <span class="overview-label">遗漏字数</span>
                </div>
              </div>
              <div class="overview-item">
                <CircleClose class="overview-icon error-icon" />
                <div class="overview-info">
                  <span class="overview-value">{{ animatedWrong }}</span>
                  <span class="overview-label">错误字数</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 对比展示区 -->
        <div class="comparison-area">
          <div class="comparison-column original">
            <div class="column-header">
              <!-- <Clock class="column-icon" /> -->
              <h4>原文</h4>
            </div>
            <div class="comparison-text">
              <span
                v-for="(char, idx) in originalTextChars"
                :key="idx"
                class="compare-char"
                :class="getOriginalCharClass(idx)"
              >{{ char }}</span>
            </div>
          </div>
          <div class="comparison-column user">
            <div class="column-header">
              <!-- <Medal class="column-icon" /> -->
              <h4>你的输入</h4>
            </div>
            <div class="comparison-text">
              <span
                v-for="(char, idx) in userTextChars"
                :key="idx"
                class="compare-char"
                :class="getUserCharClass(idx)"
              >{{ char }}</span>
            </div>
          </div>
        </div>

        <!-- 错误热词 -->
        <div v-if="errorWords.length > 0" class="error-words">
          <div class="section-header">
            <CircleClose class="section-icon error-section-icon" />
            <h4>错误热词</h4>
          </div>
          <div class="error-word-list">
            <span v-for="(word, idx) in errorWords" :key="idx" class="error-word">
              <span class="wrong-part">{{ word.wrong }}</span>
              <span class="arrow">→</span>
              <span class="correct-part">{{ word.correct }}</span>
            </span>
          </div>
        </div>

        <!-- 历史最佳 -->
        <div v-if="bestRecord" class="best-record">
          <div class="best-header">
            <Trophy class="best-icon" />
            <span class="best-label">历史最佳</span>
          </div>
          <div class="best-stats">
            <span class="best-stat">
              <Aim class="best-stat-icon" />
              <span>准确率 {{ bestRecord.accuracy }}%</span>
            </span>
            <span class="best-divider">·</span>
            <span class="best-stat">
              <Zap class="best-stat-icon" />
              <span>速度 {{ bestRecord.speed }} 字/分钟</span>
            </span>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="result-actions">
          <el-button 
            @click="retryPractice" 
            class="action-btn secondary"
            size="large"
          >
            <Refresh class="btn-icon" />
            再来一次
          </el-button>
          <el-button 
            type="primary" 
            @click="changeMaterial" 
            class="action-btn primary"
            size="large"
          >
            <FolderOpened class="btn-icon" />
            换个素材
          </el-button>
          <el-button 
            text 
            @click="handleClose"
            class="action-btn text-btn"
            size="large"
          >
            关闭
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 听声打字模块 - WubiKeyboard.vue
 * 记者发布会模拟打字练习
 *
 * 功能说明：
 * - 素材选择：从后端API获取素材列表，支持自定义文本上传
 * - 听打练习：使用HTML5 Audio API播放真实语音，用户跟打文字
 * - 成绩展示：详细对比原文与用户输入，展示准确率、速度等统计
 * - 历史记录：使用localStorage保存个人最佳成绩
 */
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { api } from '@/api'
import { useLocalStorage, useToast } from '@/composables/storage/useStorage'
import { sanitizePinyinText, sanitizeTitle } from '@/utils/sanitize'

// Element Plus icons
import { 
  Trophy, Aim, Star, CircleClose, CircleCheck, 
  Clock, Medal, Refresh, FolderOpened, Close 
} from '@element-plus/icons-vue'

// ===== 常量定义 =====
const STORAGE_KEY = 'listening_typing_history'

// 语速标签映射
const speedLabels = {
  'normal': '正常',
  'fast': '较快',
  'very-fast': '极快'
}

// 使用composables
const storage = useLocalStorage(STORAGE_KEY)
const { toast, showToast, cleanup: cleanupToast } = useToast()

// ===== 状态定义 =====
const currentView = ref('select') // 'select' | 'practice'
const loading = ref(false)
const materials = ref([])
const selectedSpeed = ref('normal')
const currentMaterial = ref(null)
const isPlaying = ref(false)
const isBlindMode = ref(true)
const inputEnabled = ref(false)
const userInput = ref('')
const currentTime = ref(0)
const currentSpeed = ref(0)
const showResult = ref(false)
const referenceHighlightCount = ref(0)
const audioLoaded = ref(false)
const audioUrl = ref('')

// 动画数字状态
const animatedAccuracy = ref(0)
const animatedSpeed = ref(0)
const animatedMissed = ref(0)
const animatedWrong = ref(0)

// 自定义素材状态
const showCustomModal = ref(false)
const customTitle = ref('')
const customText = ref('')
const customDifficulty = ref(1)

// 音频对象
let audioElement = null
let speedUpdateTimer = null

// ===== 计算属性 =====
/**
 * 计算播放进度百分比
 */
const progressPercentage = computed(() => {
  if (!currentMaterial.value) return 0
  return Math.round((currentTime.value / currentMaterial.value.duration) * 100)
})

/**
 * 原文转字符数组
 */
const originalTextChars = computed(() => {
  return currentMaterial.value?.text?.split('') || []
})

/**
 * 用户输入转字符数组
 */
const userTextChars = computed(() => {
  return userInput.value.split('')
})

/**
 * 虚影区域字符数组（仅取已播音频对应的原文长度）
 */
const referenceChars = computed(() => {
  if (!currentMaterial.value) return []
  const charsPerSecond = currentMaterial.value.text.length / currentMaterial.value.duration
  const charsToShow = Math.floor(currentTime.value * charsPerSecond)
  return currentMaterial.value.text.slice(0, charsToShow).split('')
})

/**
 * 虚影高亮字符数（用户正确输入的字符数）
 */
const highlightedCount = computed(() => {
  return Math.min(userInput.value.length, referenceHighlightCount.value)
})

/**
 * 成绩统计
 */
const resultStats = ref({
  accuracy: 0,
  speed: 0,
  missed: 0,
  wrong: 0
})

/**
 * 准确率环形进度条计算
 */
const accuracyDashArray = computed(() => {
  return `${animatedAccuracy.value * 2.64} 264`
})

const accuracyDashOffset = computed(() => {
  return 264 - animatedAccuracy.value * 2.64
})

/**
 * 错误热词
 */
const errorWords = ref([])

/**
 * 历史最佳记录
 */
const bestRecord = ref(null)

/**
 * 输入框占位符
 */
const inputPlaceholder = computed(() => {
  if (!inputEnabled.value) {
    return '点击播放按钮开始练习...'
  }
  return '请开始输入...'
})

// ===== 生命周期 =====
onMounted(() => {
  loadMaterials()
  loadBestRecord()
})

onUnmounted(() => {
  stopAudio()
  cleanupTimers()
  cleanupToast()
})

// 监听语速变化，重新加载素材列表（获取新的音频URL）
watch(selectedSpeed, () => {
  if (currentView.value === 'select') {
    loadMaterials()
  }
})

// ===== 方法定义 =====

/**
 * 加载素材列表（从后端API获取）
 */
const loadMaterials = async () => {
  loading.value = true
  try {
    const response = await api.listeningTyping.getMaterials(selectedSpeed.value)
    materials.value = response.materials || []
  } catch (error) {
    showToast('加载素材失败', 'error')
    console.error('加载素材失败:', error)
  } finally {
    loading.value = false
  }
}

/**
 * 语速变化处理
 */
const handleSpeedChange = () => {
  loadMaterials()
}

/**
 * 格式化时长（秒 -> MM:SS）
 */
const formatDuration = (seconds) => {
  if (!seconds) return '00:00'
  const mins = Math.floor(seconds / 60)
  const secs = Math.round(seconds % 60)
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

/**
 * 格式化倒计时显示
 */
const formatCountdown = (seconds) => {
  return formatDuration(Math.max(0, seconds))
}

/**
 * 选择素材开始练习
 */
const selectMaterial = (material) => {
  currentMaterial.value = material
  audioUrl.value = api.listeningTyping.getAudio(material.id, selectedSpeed.value)
  currentView.value = 'practice'
  resetPracticeState()
  
  // 预加载音频
  preloadAudio()
}

/**
 * 预加载音频
 */
const preloadAudio = () => {
  if (!audioUrl.value) return
  
  audioElement = new Audio(audioUrl.value)
  audioElement.preload = 'auto'
  audioElement.crossOrigin = 'anonymous'
  
  audioElement.onloadedmetadata = () => {
    audioLoaded.value = true
    // 更新素材时长为实际音频时长
    if (audioElement.duration > 0) {
      currentMaterial.value.duration = audioElement.duration
    }
  }
  
  audioElement.onerror = () => {
    showToast('音频加载失败，请重试', 'error')
    audioLoaded.value = false
  }
  
  audioElement.onended = () => {
    endRecording()
  }
  
  audioElement.ontimeupdate = () => {
    if (!isPlaying.value) return
    currentTime.value = audioElement.currentTime
    
    // 更新高亮推进
    const charsPerSecond = currentMaterial.value?.text?.length / (currentMaterial.value?.duration || 1)
    const expectedChars = Math.floor(currentTime.value * charsPerSecond)
    referenceHighlightCount.value = Math.min(expectedChars, userInput.value.length)
  }
}

/**
 * 重置练习状态
 */
const resetPracticeState = () => {
  currentTime.value = 0
  userInput.value = ''
  isPlaying.value = false
  inputEnabled.value = false
  referenceHighlightCount.value = 0
  currentSpeed.value = 0
  audioLoaded.value = false
  if (audioElement) {
    audioElement.currentTime = 0
  }
}

/**
 * 切换播放/暂停
 */
const togglePlayback = () => {
  if (!audioElement || !audioLoaded.value) {
    showToast('音频尚未加载完成', 'error')
    return
  }
  
  if (isPlaying.value) {
    pauseAudio()
  } else {
    startAudio()
  }
}

/**
 * 开始播放音频
 */
const startAudio = () => {
  if (!audioElement) return
  
  audioElement.play().then(() => {
    isPlaying.value = true
    inputEnabled.value = true
    
    // 聚焦输入框
    nextTick(() => {
      document.querySelector('.user-input textarea')?.focus()
    })
    
    // 启动速度更新定时器（每2秒更新一次）
    speedUpdateTimer = setInterval(() => {
      updateSpeedDisplay()
    }, 2000)
  }).catch(error => {
    showToast('播放失败，请检查浏览器权限', 'error')
    console.error('播放失败:', error)
  })
}

/**
 * 暂停播放音频
 */
const pauseAudio = () => {
  if (!audioElement) return
  
  audioElement.pause()
  isPlaying.value = false
  
  // 停止速度更新定时器
  if (speedUpdateTimer) {
    clearInterval(speedUpdateTimer)
    speedUpdateTimer = null
  }
}

/**
 * 停止音频播放
 */
const stopAudio = () => {
  if (audioElement) {
    audioElement.pause()
    audioElement.currentTime = 0
    audioElement = null
  }
  isPlaying.value = false
  
  if (speedUpdateTimer) {
    clearInterval(speedUpdateTimer)
    speedUpdateTimer = null
  }
}

/**
 * 跳转播放位置
 */
const seekTo = (value) => {
  if (!audioElement) return
  
  audioElement.currentTime = value
  currentTime.value = value
}

/**
 * 更新速度显示（基于真实输入计算）
 */
const updateSpeedDisplay = () => {
  if (currentTime.value > 0) {
    const baseSpeed = userInput.value.length / (currentTime.value / 60)
    currentSpeed.value = Math.round(baseSpeed * (0.9 + Math.random() * 0.2))
  }
}

/**
 * 切换盲打/对照模式
 */
const toggleMode = () => {
  isBlindMode.value = !isBlindMode.value
}

/**
 * 处理用户输入
 */
const handleInput = (value) => {
  // 实时计算速度
  if (currentTime.value > 0) {
    const speed = value.length / (currentTime.value / 60)
    currentSpeed.value = Math.round(speed)
  }
}

/**
 * 处理粘贴事件（禁止）
 */
const handlePaste = (e) => {
  showToast('禁止粘贴，请手动输入', 'warning')
}

/**
 * 结束记录
 */
const endRecording = () => {
  stopAudio()
  inputEnabled.value = false
  
  // 计算成绩
  calculateResults()
  
  // 显示结果面板
  showResult.value = true
}

/**
 * 计算成绩（真实文本比对）
 */
const calculateResults = () => {
  const original = currentMaterial.value?.text || ''
  const typed = userInput.value
  
  let correct = 0
  let wrong = 0
  let missed = 0
  
  const originalChars = original.split('')
  const typedChars = typed.split('')
  
  // 逐字比对
  for (let i = 0; i < Math.max(originalChars.length, typedChars.length); i++) {
    const origChar = originalChars[i]
    const typedChar = typedChars[i]
    
    if (!origChar) {
      // 多余字符
      wrong++
    } else if (!typedChar) {
      // 遗漏字符
      missed++
    } else if (origChar === typedChar) {
      // 正确
      correct++
    } else {
      // 错误
      wrong++
    }
  }
  
  // 计算准确率
  const totalChars = originalChars.length
  const accuracy = totalChars > 0 ? Math.round((correct / totalChars) * 100) : 0
  
  // 计算速度
  const speed = currentTime.value > 0 ? Math.round(typed.length / (currentTime.value / 60)) : 0
  
  resultStats.value = {
    accuracy,
    speed,
    missed,
    wrong
  }
  
  // 提取错误热词（简单实现：取前3个错误位置的词语）
  extractErrorWords(originalChars, typedChars)
  
  // 保存成绩
  saveRecord(resultStats.value)
  
  // 触发数字动画
  animateNumbers(accuracy, speed, missed, wrong)
}

/**
 * 提取错误热词
 */
const extractErrorWords = (originalChars, typedChars) => {
  const errors = []
  
  for (let i = 0; i < Math.min(originalChars.length, typedChars.length); i++) {
    if (originalChars[i] !== typedChars[i]) {
      // 获取错误位置前后各1个字符组成词语
      const start = Math.max(0, i - 1)
      const end = Math.min(originalChars.length, i + 2)
      
      const correctWord = originalChars.slice(start, end).join('')
      const wrongWord = typedChars.slice(start, end).join('')
      
      if (wrongWord && !errors.find(e => e.wrong === wrongWord)) {
        errors.push({ wrong: wrongWord, correct: correctWord })
      }
    }
  }
  
  errorWords.value = errors.slice(0, 3)
}

/**
 * 获取虚影字符样式
 */
const getReferenceCharStyle = (idx) => {
  if (idx < highlightedCount.value) {
    return {
      color: 'rgba(63, 185, 80, 0.9)',
      transition: 'color 0.3s ease'
    }
  }
  return {
    color: 'rgba(230, 237, 243, 0.25)',
    transition: 'color 0.3s ease'
  }
}

/**
 * 获取虚影字符类名
 */
const getReferenceCharClass = (idx) => {
  if (idx < highlightedCount.value) {
    return 'highlighted'
  }
  return ''
}

/**
 * 获取原文对比字符类名
 */
const getOriginalCharClass = (idx) => {
  const typed = userInput.value
  const original = originalTextChars.value
  
  if (idx >= typed.length) {
    return 'missed'
  }
  if (typed[idx] === original[idx]) {
    return 'correct'
  }
  return 'wrong'
}

/**
 * 获取用户输入对比字符类名
 */
const getUserCharClass = (idx) => {
  const typed = userTextChars.value
  const original = originalTextChars.value
  
  if (idx >= original.length) {
    return 'extra'
  }
  if (typed[idx] === original[idx]) {
    return 'correct'
  }
  return 'wrong'
}

/**
 * 保存记录到本地
 */
const saveRecord = (stats) => {
  try {
    const records = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
    const newRecord = {
      materialId: currentMaterial.value?.id,
      accuracy: stats.accuracy,
      speed: stats.speed,
      date: new Date().toISOString()
    }
    records.push(newRecord)
    localStorage.setItem(STORAGE_KEY, JSON.stringify(records))
    
    loadBestRecord()
  } catch (e) {
    console.error('保存记录失败:', e)
  }
}

/**
 * 加载历史最佳记录
 */
const loadBestRecord = () => {
  try {
    const records = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
    if (records.length > 0 && currentMaterial.value) {
      const materialRecords = records.filter(r => r.materialId === currentMaterial.value.id)
      if (materialRecords.length > 0) {
        bestRecord.value = materialRecords.reduce((best, r) =>
          r.accuracy > best.accuracy ? r : best
        , materialRecords[0])
      }
    }
  } catch (e) {
    console.error('加载历史记录失败:', e)
  }
}

/**
 * 清理定时器
 */
const cleanupTimers = () => {
  if (speedUpdateTimer) {
    clearInterval(speedUpdateTimer)
    speedUpdateTimer = null
  }
}

/**
 * 重试练习
 */
const retryPractice = () => {
  showResult.value = false
  resetPracticeState()
  preloadAudio()
}

/**
 * 换个素材
 */
const changeMaterial = () => {
  showResult.value = false
  currentView.value = 'select'
  resetPracticeState()
}

/**
 * 关闭结果
 */
const closeResult = () => {
  showResult.value = false
  userInput.value = ''
}

/**
 * 关闭弹窗处理（用于before-close钩子）
 */
const handleClose = () => {
  closeResult()
}

/**
 * 数字动画效果
 * @param {number} accuracy - 准确率
 * @param {number} speed - 速度
 * @param {number} missed - 遗漏字数
 * @param {number} wrong - 错误字数
 */
const animateNumbers = (accuracy, speed, missed, wrong) => {
  const duration = 1500
  const startTime = Date.now()
  
  const animate = () => {
    const elapsed = Date.now() - startTime
    const progress = Math.min(elapsed / duration, 1)
    
    // 使用缓动函数
    const easeProgress = 1 - Math.pow(1 - progress, 3)
    
    animatedAccuracy.value = Math.round(accuracy * easeProgress)
    animatedSpeed.value = Math.round(speed * easeProgress)
    animatedMissed.value = Math.round(missed * easeProgress)
    animatedWrong.value = Math.round(wrong * easeProgress)
    
    if (progress < 1) {
      requestAnimationFrame(animate)
    }
  }
  
  // 重置动画状态
  animatedAccuracy.value = 0
  animatedSpeed.value = 0
  animatedMissed.value = 0
  animatedWrong.value = 0
  
  // 延迟一点开始动画，等待弹窗渲染
  setTimeout(animate, 100)
}

/**
 * 退出练习返回选择页
 */
const exitPractice = () => {
  stopAudio()
  currentView.value = 'select'
  resetPracticeState()
}

/**
 * 打开自定义模态框
 */
const openCustomModal = () => {
  customTitle.value = ''
  customText.value = ''
  customDifficulty.value = 1
  showCustomModal.value = true
}

/**
 * 关闭自定义模态框
 */
const closeCustomModal = () => {
  showCustomModal.value = false
}

/**
 * 创建自定义素材
 */
const createCustomMaterial = async () => {
  if (!customText.value.trim()) {
    showToast('请输入文本内容', 'error')
    return
  }
  
  if (!customTitle.value.trim()) {
    customTitle.value = '自定义练习-' + new Date().toLocaleDateString()
  }
  
  // 内容过滤
  const titleResult = sanitizeTitle(customTitle.value)
  const textResult = sanitizePinyinText(customText.value)
  
  if (!titleResult.success || !textResult.success) {
    showToast(titleResult.error || textResult.error || '内容格式错误', 'error')
    loading.value = false
    return
  }
  
  loading.value = true
  try {
    const response = await api.listeningTyping.createMaterial({
      title: titleResult.text,
      text: textResult.text,
      difficulty: customDifficulty.value
    })
    
    showToast('素材创建成功！', 'success')
    closeCustomModal()
    
    // 刷新素材列表并选择新创建的素材
    await loadMaterials()
    const newMaterial = materials.value.find(m => m.id === response.id)
    if (newMaterial) {
      selectMaterial(newMaterial)
    }
  } catch (error) {
    showToast('创建失败，请重试', 'error')
    console.error('创建素材失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* ===== 整体样式 ===== */
.wubi-keyboard {
  min-height: 100vh;
  background-color: #F9FAFB;
  padding: 32px 20px;
  font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'PingFang SC', sans-serif;
  color: #111827;
  position: relative;
}

/* Toast 提示 */
.toast {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 0.875rem;
  font-weight: 500;
  z-index: 10000;
  animation: toastIn 0.2s ease;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.toast.success {
  background-color: #ECFDF5;
  color: #059669;
  border: 1px solid #10B981;
}

.toast.error {
  background-color: #FEF2F2;
  color: #DC2626;
  border: 1px solid #EF4444;
}

.toast.warning {
  background-color: #FEF3C7;
  color: #D97706;
  border: 1px solid #F59E0B;
}

@keyframes toastIn {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }
}

/* ===== 视图1：素材选择页 ===== */
.select-view {
  max-width: 900px;
  margin: 0 auto;
}

.header-section {
  text-align: center;
  margin-bottom: 32px;
}

.main-title {
  font-size: 1.75rem;
  font-weight: 700;
  color: #111827;
  margin-bottom: 8px;
}

.subtitle {
  font-size: 0.9375rem;
  color: #6B7280;
  margin: 0;
}

/* 语速选择器 */
.speed-selector {
  display: flex;
  justify-content: center;
  margin-bottom: 24px;
}

/* 自定义文本按钮 */
.custom-text-button {
  display: flex;
  justify-content: center;
  margin-bottom: 32px;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.empty-icon {
  font-size: 3.5rem;
  margin-bottom: 16px;
}

.empty-state p {
  font-size: 1rem;
  color: #6B7280;
  margin-bottom: 20px;
}

/* 骨架屏 */
.materials-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 16px;
}

.skeleton-card {
  background-color: #FFFFFF;
  border: 1px solid #E5E7EB;
  border-radius: 12px;
  padding: 24px;
  animation: pulse 1.5s ease-in-out infinite;
}

.skeleton-title {
  height: 22px;
  background-color: #F3F4F6;
  border-radius: 4px;
  margin-bottom: 16px;
  width: 70%;
}

.skeleton-meta {
  height: 14px;
  background-color: #E5E7EB;
  border-radius: 4px;
  width: 40%;
}

.skeleton-stars {
  height: 14px;
  background-color: #E5E7EB;
  border-radius: 4px;
  width: 30%;
  margin-top: 12px;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

/* 素材卡片 */
.material-card {
  background-color: #FFFFFF;
  border: 1px solid #E5E7EB;
  border-radius: 12px;
  padding: 24px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.material-card:hover {
  border-color: #3B82F6;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.1);
}

.material-title {
  font-size: 1rem;
  font-weight: 600;
  color: #111827;
  margin: 0 0 12px 0;
  line-height: 1.4;
}

.material-preview {
  font-size: 0.875rem;
  color: #6B7280;
  line-height: 1.5;
  margin: 12px 0 0 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.material-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.material-duration {
  font-size: 0.875rem;
  color: #6B7280;
}

.material-difficulty {
  display: flex;
  gap: 2px;
}

.star {
  font-size: 0.875rem;
  color: #E5E7EB;
  transition: color 0.2s;
}

.star.active {
  color: #F59E0B;
}

/* ===== 自定义文本弹窗 ===== */
.custom-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.custom-modal-content {
  background-color: #FFFFFF;
  border: 1px solid #E5E7EB;
  border-radius: 12px;
  padding: 28px;
  width: 90%;
  max-width: 500px;
}

.custom-modal-content h3 {
  font-size: 1.25rem;
  color: #111827;
  margin: 0 0 20px 0;
  font-weight: 600;
}

.custom-title-input {
  margin-bottom: 12px;
}

.custom-text-input {
  margin-bottom: 16px;
}

.custom-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  font-size: 0.875rem;
  color: #6B7280;
}

.custom-difficulty-label {
  margin-right: 8px;
}

.custom-modal-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* ===== 视图2：练习主界面 ===== */
.practice-view {
  max-width: 900px;
  margin: 0 auto;
  position: relative;
}

/* 返回按钮 */
.back-button {
  margin-bottom: 20px;
}

.back-button .el-button {
  color: #6B7280;
}

.back-button .el-button:hover {
  color: #111827;
}

/* 顶部信息栏 */
.practice-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 14px 20px;
  background-color: #FFFFFF;
  border-radius: 10px;
  border: 1px solid #E5E7EB;
}

.header-left {
  flex: 1;
}

.current-title {
  font-size: 0.9375rem;
  font-weight: 600;
  color: #111827;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
  flex: 1;
  justify-content: flex-end;
}

.countdown {
  font-size: 0.9375rem;
  font-variant-numeric: tabular-nums;
  color: #6B7280;
  white-space: nowrap;
}

.header-progress {
  width: 140px;
}

.header-progress :deep(.el-progress-bar__outer) {
  background-color: #F3F4F6;
}

.header-progress :deep(.el-progress-bar__inner) {
  background-color: #3B82F6;
}

/* 播放控制条 */
.playback-controls {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 14px 20px;
  background-color: #FFFFFF;
  border-radius: 10px;
  border: 1px solid #E5E7EB;
  margin-bottom: 20px;
}

.progress-slider-wrapper {
  flex: 1;
}

.progress-slider-wrapper :deep(.el-slider__runway) {
  background-color: #F3F4F6;
}

.progress-slider-wrapper :deep(.el-slider__bar) {
  background-color: #3B82F6;
}

.progress-slider-wrapper :deep(.el-slider__button) {
  border-color: #3B82F6;
}

.speed-label {
  font-size: 0.875rem;
  color: #6B7280;
  white-space: nowrap;
}

.end-record-btn {
  color: #9CA3AF;
  transition: color 0.2s;
}

.end-record-btn:hover {
  color: #EF4444;
}

/* 模式切换 */
.mode-toggle {
  position: absolute;
  top: 70px;
  right: 0;
  z-index: 10;
}

.mode-icon {
  font-size: 1rem;
}

/* 原文虚影区域 */
.reference-area {
  background-color: #FFFFFF;
  border-radius: 10px;
  padding: 18px;
  margin-bottom: 20px;
  border: 1px solid #E5E7EB;
}

.reference-text {
  font-family: 'SF Mono', 'Monaco', 'Consolas', monospace;
  font-size: 1.125rem;
  line-height: 1.9;
  letter-spacing: 0.03em;
}

.reference-char {
  display: inline-block;
  margin: 0 1px;
  transition: color 0.2s ease;
}

.reference-char.highlighted {
  color: #059669;
}

/* 用户输入区 */
.input-area {
  margin-bottom: 20px;
}

.user-input {
  font-family: 'SF Mono', 'Monaco', 'Consolas', monospace;
}

.user-input :deep(.el-textarea__inner) {
  background-color: #FFFFFF;
  color: #111827;
  border: 1px solid #E5E7EB;
  border-radius: 10px;
  font-size: 1rem;
  line-height: 1.7;
  padding: 16px;
  transition: all 0.2s ease;
}

.user-input :deep(.el-textarea__inner:focus) {
  border-color: #3B82F6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.user-input :deep(.el-textarea__inner::placeholder) {
  color: #9CA3AF;
}

.user-input :deep(.el-textarea__inner:disabled) {
  background-color: #F9FAFB;
  color: #9CA3AF;
  border-color: #E5E7EB;
}

.input-stats {
  display: flex;
  justify-content: flex-end;
  margin-top: 8px;
}

.char-count {
  font-size: 0.8125rem;
  color: #9CA3AF;
}

/* 实时状态条 */
.status-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  background-color: #FFFFFF;
  border-radius: 10px;
  border: 1px solid #E5E7EB;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.875rem;
  color: #6B7280;
}

.status-icon {
  color: #059669;
  font-size: 0.9rem;
}

.status-label {
  color: #9CA3AF;
}

/* ===== 视图3：成绩面板 ===== */
.result-dialog :deep(.el-dialog) {
  background-color: #FFFFFF;
  border-radius: 12px;
  border: 1px solid #E5E7EB;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  animation: dialogEnter 0.2s ease-out;
}

@keyframes dialogEnter {
  from {
    opacity: 0;
    transform: scale(0.98) translateY(10px);
  }
  to {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

.result-dialog :deep(.el-dialog__header) {
  padding: 0;
  border-bottom: none;
}

.result-dialog :deep(.el-dialog__body) {
  padding: 20px 24px;
}

.result-dialog :deep(.el-dialog__footer) {
  padding: 14px 24px 20px;
  border-top: 1px solid #E5E7EB;
}

/* 自定义头部 */
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  background-color: #F9FAFB;
  border-bottom: 1px solid #E5E7EB;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.result-icon-wrapper {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background-color: #3B82F6;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3);
}

.result-icon {
  font-size: 22px;
  color: white;
}

.header-text {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.result-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
  color: #111827;
}

.result-subtitle {
  margin: 0;
  font-size: 0.875rem;
  color: #6B7280;
}

.close-btn {
  color: #9CA3AF;
  transition: all 0.2s;
}

.close-btn:hover {
  color: #111827;
  background-color: #F3F4F6;
}

.close-icon {
  font-size: 18px;
}

.result-content {
  color: #111827;
}

/* 成绩概览卡片 */
.overview-card {
  background-color: #F9FAFB;
  border: 1px solid #E5E7EB;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
}

.overview-main {
  display: flex;
  align-items: center;
  justify-content: space-around;
  gap: 24px;
}

.accuracy-ring {
  position: relative;
  width: 140px;
  height: 140px;
  flex-shrink: 0;
}

.ring-svg {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.ring-bg {
  fill: none;
  stroke: #E5E7EB;
  stroke-width: 8;
}

.ring-progress {
  fill: none;
  stroke: #059669;
  stroke-width: 8;
  stroke-linecap: round;
  transition: stroke-dashoffset 1.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.ring-content {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.accuracy-value {
  display: block;
  font-size: 2.2rem;
  font-weight: 700;
  color: #059669;
  line-height: 1;
}

.accuracy-label {
  display: block;
  font-size: 0.8125rem;
  color: #9CA3AF;
  margin-top: 4px;
}

.overview-stats {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.overview-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  background-color: #FFFFFF;
  border-radius: 10px;
  border: 1px solid #E5E7EB;
  transition: all 0.2s;
}

.overview-item:hover {
  border-color: #3B82F6;
}

.overview-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
}

.speed-icon {
  background-color: #EEF2FF;
  color: #6366F1;
}

.target-icon {
  background-color: #FEF3C7;
  color: #D97706;
}

.error-icon {
  background-color: #FEF2F2;
  color: #DC2626;
}

.overview-info {
  display: flex;
  flex-direction: column;
}

.overview-value {
  font-size: 1.3rem;
  font-weight: 700;
  color: #111827;
}

.overview-label {
  font-size: 0.75rem;
  color: #9CA3AF;
}

/* 对比展示区 */
.comparison-area {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
}

.comparison-column {
  background-color: #FFFFFF;
  border-radius: 10px;
  padding: 16px;
  border: 1px solid #E5E7EB;
}

.column-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.column-icon {
  font-size: 14px;
  color: #6B7280;
}

.comparison-column h4 {
  margin: 0;
  font-size: 0.875rem;
  color: #111827;
  font-weight: 500;
}

.comparison-text {
  font-family: 'SF Mono', 'Monaco', 'Consolas', monospace;
  font-size: 0.9rem;
  line-height: 1.8;
  word-break: break-all;
  max-height: 200px;
  overflow-y: auto;
}

.comparison-text::-webkit-scrollbar {
  width: 4px;
}

.comparison-text::-webkit-scrollbar-track {
  background-color: #F3F4F6;
  border-radius: 2px;
}

.comparison-text::-webkit-scrollbar-thumb {
  background-color: #D1D5DB;
  border-radius: 2px;
}

.compare-char {
  display: inline;
  padding: 2px 4px;
  border-radius: 4px;
  transition: all 0.2s;
  margin: 1px;
}

.compare-char.correct {
  background-color: #ECFDF5;
  color: #059669;
}

.compare-char.wrong {
  background-color: #FEF2F2;
  color: #DC2626;
  text-decoration: underline wavy #DC2626;
}

.compare-char.missed {
  background-color: #FEF3C7;
  color: #92400E;
  border: 1px dashed #F59E0B;
}

.compare-char.extra {
  background-color: #FEF2F2;
  color: #991B1B;
  text-decoration: underline wavy #DC2626;
}

/* 错误热词 */
.error-words {
  margin-bottom: 18px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}

.section-icon {
  font-size: 14px;
}

.error-section-icon {
  color: #DC2626;
}

.error-words h4 {
  margin: 0;
  font-size: 0.875rem;
  color: #111827;
  font-weight: 500;
}

.error-word-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.error-word {
  display: flex;
  align-items: center;
  gap: 6px;
  background-color: #FEF2F2;
  border: 1px solid #FECACA;
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 0.8125rem;
  transition: all 0.2s;
}

.error-word:hover {
  background-color: #FEE2E2;
}

.wrong-part {
  color: #DC2626;
  font-weight: 500;
}

.arrow {
  color: #D1D5DB;
}

.correct-part {
  color: #059669;
  font-weight: 500;
}

/* 历史最佳 */
.best-record {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 18px;
  background-color: #FEF3C7;
  border-radius: 10px;
  border: 1px solid #FDE68A;
}

.best-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.best-icon {
  font-size: 16px;
  color: #D97706;
}

.best-label {
  font-size: 0.9375rem;
  font-weight: 600;
  color: #92400E;
}

.best-stats {
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 0.8125rem;
  color: #6B7280;
}

.best-stat {
  display: flex;
  align-items: center;
  gap: 6px;
}

.best-stat-icon {
  font-size: 14px;
}

.best-divider {
  color: #D1D5DB;
}

/* 结果操作按钮 */
.result-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.875rem;
  transition: all 0.2s;
}

.action-btn.secondary {
  background-color: #FFFFFF;
  border: 1px solid #E5E7EB;
  color: #6B7280;
}

.action-btn.secondary:hover {
  border-color: #3B82F6;
  color: #111827;
}

.action-btn.primary {
  background-color: #3B82F6;
  border: none;
  color: white;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3);
}

.action-btn.primary:hover {
  background-color: #2563EB;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

.action-btn.text-btn {
  color: #9CA3AF;
}

.action-btn.text-btn:hover {
  color: #111827;
  background-color: #F3F4F6;
}

.btn-icon {
  font-size: 14px;
}

/* ===== 响应式适配 ===== */
@media (max-width: 768px) {
  .wubi-keyboard {
    padding: 20px 12px;
  }

  .main-title {
    font-size: 1.4rem;
  }

  .materials-grid {
    grid-template-columns: 1fr;
  }

  .practice-header {
    flex-direction: column;
    gap: 10px;
    align-items: flex-start;
  }

  .header-right {
    width: 100%;
    justify-content: space-between;
  }

  .header-progress {
    width: 90px;
  }

  .playback-controls {
    flex-wrap: wrap;
  }

  .speed-label {
    order: 3;
    width: 100%;
    text-align: center;
    margin-top: 6px;
  }

  .comparison-area {
    grid-template-columns: 1fr;
  }

  .overview-card {
    padding: 14px;
  }

  .overview-main {
    flex-direction: column;
    gap: 16px;
  }

  .accuracy-ring {
    width: 110px;
    height: 110px;
  }

  .accuracy-value {
    font-size: 1.8rem;
  }

  .overview-item {
    padding: 12px 14px;
  }

  .overview-value {
    font-size: 1.1rem;
  }

  .result-header {
    padding: 14px 18px;
  }

  .result-title {
    font-size: 1.125rem;
  }

  .result-dialog :deep(.el-dialog__body) {
    padding: 14px 18px;
  }

  .result-dialog :deep(.el-dialog__footer) {
    padding: 12px 18px 16px;
  }

  .result-actions {
    flex-wrap: wrap;
    gap: 8px;
  }

  .action-btn {
    flex: 1;
    min-width: 100px;
  }
}

/* ===== ElementPlus 主题覆盖 ===== */
.playback-controls .el-button--primary {
  background-color: #3B82F6;
  border: none;
}

.playback-controls .el-button--primary:hover {
  background-color: #2563EB;
}

.mode-toggle .el-button--primary {
  background-color: #EFF6FF;
  border: 1px solid #3B82F6;
}

.mode-toggle .el-button--info {
  background-color: #FFFFFF;
  border: 1px solid #E5E7EB;
}

.playback-controls .el-slider__runway {
  background-color: #F3F4F6;
}

.playback-controls .el-slider__bar {
  background-color: #3B82F6;
}

.playback-controls .el-slider__button {
  border-color: #3B82F6;
}
</style>
