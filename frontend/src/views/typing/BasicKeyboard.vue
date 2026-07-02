<template>
  <div class="keyboard-practice">
    <!-- 顶部状态栏 -->
    <div class="practice-header">
      <div class="level-info">
        <span class="level-label">当前关卡</span>
        <span class="level-name">{{ store.currentLevel?.name || '选择关卡' }}</span>
      </div>
      <div class="stats-row">
        <div class="stat-item">
          <span class="stat-value">{{ store.accuracy }}%</span>
          <span class="stat-label">准确率</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ store.wpm }}</span>
          <span class="stat-label">WPM</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ formatTime(store.elapsedTime) }}</span>
          <span class="stat-label">用时</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ store.correctCount }}/{{ store.sequence.length }}</span>
          <span class="stat-label">进度</span>
        </div>
      </div>
    </div>

    <!-- 难度等级选择 -->
    <div class="difficulty-selector">
      <span class="selector-label">难度等级:</span>
      <button
        v-for="diff in store.difficultyLevels"
        :key="diff.id"
        :class="['diff-btn', { active: store.currentDifficulty === diff.id }]"
        @click="store.selectDifficulty(diff.id)"
      >
        {{ diff.name }}
      </button>
      <span class="difficulty-desc">{{ store.currentDifficultyConfig.description }}</span>
    </div>

    <!-- 关卡选择区 -->
    <div class="level-selector">
      <button
        v-for="level in store.levels"
        :key="level.id"
        :class="['level-btn', { 
          active: store.currentLevel?.id === level.id, 
          locked: !store.isLevelUnlocked(level.id),
          completed: store.hasCompletedLevel(level.id)
        }]"
        :disabled="!store.isLevelUnlocked(level.id)"
        @click="store.selectLevel(level)"
      >
        <span class="level-num">{{ level.id }}</span>
        <span class="level-title">{{ level.name }}</span>
        <el-icon v-if="store.hasCompletedLevel(level.id)" class="completed-icon">
          <Check />
        </el-icon>
        <el-icon v-else-if="!store.isLevelUnlocked(level.id)" class="locked-icon">
          <Lock />
        </el-icon>
      </button>
    </div>

    <!-- 练习序列展示区 -->
    <div class="practice-area" v-if="store.currentLevel && store.isPracticing">
      <div class="sequence-display">
        <span
          v-for="(char, index) in store.sequence"
          :key="index"
          :class="getCharClass(index)"
        >
          {{ char }}
        </span>
      </div>
      <div class="input-hint">
        <span>当前目标:</span>
        <span class="target-key">{{ store.currentTarget }}</span>
      </div>
    </div>

    <!-- 开始练习按钮 -->
    <div class="action-area" v-if="store.currentLevel && !store.isPracticing">
      <el-button 
        type="primary" 
        size="large"
        @click="store.startPractice"
      >
        开始练习
      </el-button>
    </div>

    <!-- 虚拟键盘 -->
    <div class="keyboard-wrapper">
      <VirtualKeyboard
        ref="virtualKeyboardRef"
        :show-input-area="false"
        :show-stats="false"
        :disabled="!store.isPracticing"
        :highlight-keys="store.highlightKeys"
        :current-target="store.currentTarget"
        :key-status="store.keyStatus"
      />
    </div>

    <!-- 通关弹窗 -->
    <el-dialog
      v-model="showResult"
      title="练习完成！"
      :width="'400px'"
      :close-on-click-modal="false"
    >
      <div class="result-content">
        <div class="result-stats">
          <div class="result-stat">
            <span class="result-value">{{ finalStats.accuracy }}%</span>
            <span class="result-label">准确率</span>
            <span class="threshold-hint">需要 ≥ {{ store.currentDifficultyConfig.accuracyThreshold }}%</span>
          </div>
          <div class="result-stat">
            <span class="result-value">{{ finalStats.wpm }}</span>
            <span class="result-label">速度 (WPM)</span>
            <span class="threshold-hint">需要 ≥ {{ store.currentDifficultyConfig.wpmThreshold }}</span>
          </div>
          <div class="result-stat">
            <span class="result-value">{{ formatTime(finalStats.time) }}</span>
            <span class="result-label">用时</span>
          </div>
        </div>
        <div class="result-message">
          <template v-if="finalStats.passed">
            <span class="pass-text">🎉 恭喜通关！</span>
            <p>已解锁下一关</p>
          </template>
          <template v-else>
            <span class="fail-text">继续加油！</span>
            <p>当前难度: {{ store.currentDifficultyConfig.name }}，通关需要达到准确率{{ store.currentDifficultyConfig.accuracyThreshold }}%且速度{{ store.currentDifficultyConfig.wpmThreshold }}WPM</p>
          </template>
        </div>
      </div>
      <template #footer>
        <el-button @click="closeResult">关闭</el-button>
        <el-button type="primary" @click="restartPractice">再玩一次</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
/**
 * BasicKeyboard.vue - 基础键位练习页面
 * 
 * @description
 * 提供基础键位练习功能，使用 Pinia store 管理状态
 * 支持多难度等级、关卡解锁、进度持久化等功能
 */
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { Check, Lock } from '@element-plus/icons-vue'
import VirtualKeyboard from './components/VirtualKeyboard.vue'
import { useKeyboardPracticeStore } from '@/stores/keyboardPractice'

// 使用 Pinia store
const store = useKeyboardPracticeStore()

// 本地 UI 状态
const showResult = ref(false)
const finalStats = ref({ accuracy: 0, wpm: 0, time: 0, passed: false })

// 定时器引用
let timerInterval: ReturnType<typeof setInterval> | null = null

/**
 * 格式化时间显示
 */
const formatTime = (ms: number): string => {
  const seconds = Math.floor(ms / 1000)
  const minutes = Math.floor(seconds / 60)
  const remainingSeconds = seconds % 60
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`
}

/**
 * 获取字符样式类
 */
const getCharClass = (index: number): string[] => {
  const classes = ['char-item']
  if (index < store.currentIndex) {
    classes.push('completed')
  } else if (index === store.currentIndex) {
    classes.push('current')
  }
  return classes
}

/**
 * 关闭结果弹窗
 */
const closeResult = (): void => {
  showResult.value = false
}

/**
 * 重新开始练习
 */
const restartPractice = (): void => {
  showResult.value = false
  store.startPractice()
}

/**
 * 处理键盘按下事件
 */
const handleKeyDown = (event: KeyboardEvent): void => {
  if (!store.isPracticing) return
  
  const key = event.key.toUpperCase()
  
  // 忽略特殊按键
  const ignoredKeys = ['SHIFT', 'CTRL', 'ALT', 'META', 'TAB', 'ENTER', 'ESC', 'CAPSLOCK']
  if (ignoredKeys.includes(key)) {
    event.preventDefault()
    return
  }
  
  // 处理退格键
  if (event.key === 'Backspace') {
    event.preventDefault()
    store.backspace()
    return
  }
  
  // 只处理字母和标点
  if (!/^[A-Z,\.;\/]$/.test(key)) return
  
  event.preventDefault()
  
  const target = store.currentTarget
  
  if (key === target) {
    store.handleCorrectKey(key)
    
    // 检查是否完成
    if (store.currentIndex >= store.sequence.length) {
      finishPractice()
    }
  } else {
    store.handleErrorKey(key)
  }
}

/**
 * 完成练习
 */
const finishPractice = (): void => {
  if (timerInterval) {
    clearInterval(timerInterval)
    timerInterval = null
  }
  
  const result = store.finishPractice()
  finalStats.value = result
  showResult.value = true
}

// 监听练习状态，启动/停止计时器
watch(() => store.isPracticing, (isPracticing) => {
  if (isPracticing) {
    timerInterval = setInterval(() => {
      store.updateTimer()
    }, 100)
  } else if (timerInterval) {
    clearInterval(timerInterval)
    timerInterval = null
  }
})

// 生命周期钩子
onMounted(() => {
  store.initialize()
  window.addEventListener('keydown', handleKeyDown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
  if (timerInterval) {
    clearInterval(timerInterval)
  }
})
</script>

<style scoped>
.keyboard-practice {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

/* 顶部状态栏 */
.practice-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
  margin-bottom: 20px;
}

.level-info {
  display: flex;
  flex-direction: column;
}

.level-label {
  font-size: 12px;
  opacity: 0.8;
  margin-bottom: 4px;
}

.level-name {
  font-size: 24px;
  font-weight: bold;
}

.stats-row {
  display: flex;
  gap: 30px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
}

.stat-label {
  font-size: 12px;
  opacity: 0.8;
}

/* 难度等级选择器 */
.difficulty-selector {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: white;
  border-radius: 12px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.selector-label {
  font-weight: 500;
  color: #333;
  font-size: 14px;
}

.diff-btn {
  padding: 8px 20px;
  border: 2px solid #e0e0e0;
  border-radius: 20px;
  background: white;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 14px;
  font-weight: 500;
}

.diff-btn:hover {
  border-color: #667eea;
}

.diff-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: #667eea;
  color: white;
}

.difficulty-desc {
  margin-left: auto;
  font-size: 13px;
  color: #888;
}

/* 关卡选择区 */
.level-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 20px;
}

.level-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px 24px;
  background: white;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  min-width: 100px;
}

.level-btn:hover:not(.locked) {
  border-color: #667eea;
  transform: translateY(-2px);
}

.level-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: #667eea;
  color: white;
}

.level-btn.locked {
  opacity: 0.5;
  cursor: not-allowed;
}

.level-btn.completed:not(.active) {
  border-color: #10b981;
}

.level-num {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 4px;
}

.level-title {
  font-size: 14px;
}

.completed-icon {
  color: #10b981;
  margin-top: 4px;
}

.locked-icon {
  color: #9ca3af;
  margin-top: 4px;
}

/* 练习序列展示区 */
.practice-area {
  background: white;
  border-radius: 12px;
  padding: 30px;
  margin-bottom: 20px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.sequence-display {
  font-size: 28px;
  font-family: 'Consolas', 'Monaco', monospace;
  letter-spacing: 4px;
  line-height: 1.6;
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  min-height: 80px;
}

.char-item {
  display: inline-block;
  padding: 4px 8px;
  border-radius: 4px;
  transition: all 0.2s;
}

.char-item.completed {
  color: #10b981;
  opacity: 0.6;
}

.char-item.current {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 0 15px rgba(102, 126, 234, 0.5);
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
}

.input-hint {
  margin-top: 20px;
  font-size: 16px;
  color: #666;
  display: flex;
  align-items: center;
  gap: 10px;
}

.target-key {
  font-size: 24px;
  font-weight: bold;
  color: #667eea;
}

/* 操作按钮区 */
.action-area {
  display: flex;
  justify-content: center;
  margin-bottom: 20px;
}

/* 虚拟键盘容器 */
.keyboard-wrapper {
  margin-top: 20px;
}

/* 通关弹窗 */
.result-content {
  text-align: center;
}

.result-stats {
  display: flex;
  justify-content: center;
  gap: 40px;
  margin-bottom: 20px;
}

.result-stat {
  display: flex;
  flex-direction: column;
}

.threshold-hint {
  font-size: 11px;
  color: #999;
  margin-top: 4px;
}

.result-value {
  font-size: 32px;
  font-weight: bold;
  color: #667eea;
}

.result-label {
  font-size: 14px;
  color: #666;
  margin-top: 4px;
}

.result-message {
  padding: 20px;
  background: #f9fafb;
  border-radius: 8px;
}

.pass-text {
  font-size: 24px;
  font-weight: bold;
  color: #10b981;
  display: block;
  margin-bottom: 8px;
}

.fail-text {
  font-size: 24px;
  font-weight: bold;
  color: #ef4444;
  display: block;
  margin-bottom: 8px;
}

.result-message p {
  color: #666;
  font-size: 14px;
  margin: 0;
}
</style>
