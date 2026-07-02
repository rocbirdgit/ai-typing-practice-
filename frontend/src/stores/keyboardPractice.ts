import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

/**
 * 难度等级配置类型
 */
export interface DifficultyConfig {
  id: string
  name: string
  accuracyThreshold: number
  wpmThreshold: number
  sequenceLength: [number, number]
  description: string
}

/**
 * 关卡配置类型
 */
export interface LevelConfig {
  id: number
  name: string
  keys: string[]
  description: string
}

/**
 * 关卡成绩类型
 */
export interface LevelScore {
  accuracy: number
  wpm: number
  time: number
}

/**
 * 存储数据类型
 */
interface StorageData {
  unlocked: Record<string, number[]>
  scores: Record<string, Record<number, LevelScore>>
  difficulty: string
}

/**
 * 键位练习状态管理 Store
 * 
 * @description
 * 管理键位练习模块的状态，包括难度等级、关卡进度、最佳成绩等
 * 支持按难度等级独立存储进度数据
 */
export const useKeyboardPracticeStore = defineStore('keyboardPractice', () => {
  // ==================== 静态配置 ====================
  
  /**
   * 难度等级配置
   */
  const difficultyLevels = ref<DifficultyConfig[]>([
    { id: 'easy', name: '初级', accuracyThreshold: 70, wpmThreshold: 15, sequenceLength: [15, 25], description: '适合初学者入门' },
    { id: 'medium', name: '中级', accuracyThreshold: 85, wpmThreshold: 25, sequenceLength: [25, 40], description: '适合有一定基础的用户' },
    { id: 'hard', name: '高级', accuracyThreshold: 95, wpmThreshold: 35, sequenceLength: [35, 50], description: '挑战打字高手' }
  ])

  /**
   * 关卡配置
   */
  const levels = ref<LevelConfig[]>([
    { id: 1, name: '左手食指', keys: ['F', 'G'], description: '练习左手食指区域' },
    { id: 2, name: '右手食指', keys: ['H', 'J'], description: '练习右手食指区域' },
    { id: 3, name: '食指综合', keys: ['F', 'G', 'H', 'J'], description: '双手食指练习' },
    { id: 4, name: '中指练习', keys: ['D', 'E', 'K', 'L'], description: '练习中指区域' },
    { id: 5, name: '无名指练习', keys: ['S', 'W', 'O', 'L'], description: '练习无名指区域' },
    { id: 6, name: '小指练习', keys: ['A', 'Q', 'P', ';'], description: '练习小指区域' },
    { id: 7, name: '左手全手', keys: ['Q', 'W', 'E', 'S', 'D', 'F', 'A', 'Z', 'X', 'C'], description: '左手全部键位' },
    { id: 8, name: '右手全手', keys: ['Y', 'U', 'I', 'O', 'P', 'J', 'K', 'L', 'M', ',', '.', ';'], description: '右手全部键位' }
  ])

  // ==================== 响应式状态 ====================
  
  /**
   * 当前选中的难度等级
   */
  const currentDifficulty = ref<string>('easy')

  /**
   * 当前选中的关卡
   */
  const currentLevel = ref<LevelConfig | null>(null)

  /**
   * 各难度等级的解锁关卡（使用数组确保响应式）
   */
  const unlockedLevels = ref<Record<string, number[]>>({
    easy: [1],
    medium: [1],
    hard: [1]
  })

  /**
   * 各难度等级的最佳成绩
   */
  const bestScores = ref<Record<string, Record<number, LevelScore>>>({
    easy: {},
    medium: {},
    hard: {}
  })

  /**
   * 练习状态
   */
  const isPracticing = ref<boolean>(false)
  const sequence = ref<string>('')
  const currentIndex = ref<number>(0)
  const correctCount = ref<number>(0)
  const errorCount = ref<number>(0)
  const startTime = ref<number>(0)
  const elapsedTime = ref<number>(0)
  const keyStatus = ref<Record<string, string>>({})

  // ==================== 计算属性 ====================

  /**
   * 获取当前难度配置
   */
  const currentDifficultyConfig = computed<DifficultyConfig>(() => {
    return difficultyLevels.value.find(d => d.id === currentDifficulty.value) || difficultyLevels.value[0]
  })

  /**
   * 计算准确率
   */
  const accuracy = computed<number>(() => {
    const total = correctCount.value + errorCount.value
    if (total === 0) return 100
    return Math.round((correctCount.value / total) * 100)
  })

  /**
   * 计算 WPM (每分钟字数)
   */
  const wpm = computed<number>(() => {
    if (elapsedTime.value === 0 || correctCount.value === 0) return 0
    const minutes = elapsedTime.value / 60000
    const words = correctCount.value / 5
    return Math.round(words / minutes) || 0
  })

  /**
   * 获取当前目标字符
   */
  const currentTarget = computed<string>(() => {
    if (!isPracticing.value || currentIndex.value >= sequence.value.length) return ''
    return sequence.value[currentIndex.value]
  })

  /**
   * 获取当前难度的高亮按键列表
   */
  const highlightKeys = computed<string[]>(() => {
    return currentLevel.value?.keys || []
  })

  // ==================== 方法 ====================

  /**
   * 检查关卡是否解锁
   */
  const isLevelUnlocked = (levelId: number): boolean => {
    return unlockedLevels.value[currentDifficulty.value]?.includes(levelId) || false
  }

  /**
   * 检查关卡是否已完成
   */
  const hasCompletedLevel = (levelId: number): boolean => {
    return !!bestScores.value[currentDifficulty.value]?.[levelId]
  }

  /**
   * 选择难度等级
   */
  const selectDifficulty = (diffId: string): void => {
    currentDifficulty.value = diffId
    saveProgress()
  }

  /**
   * 选择关卡
   */
  const selectLevel = (level: LevelConfig): void => {
    if (!isLevelUnlocked(level.id)) return
    currentLevel.value = level
    resetPractice()
  }

  /**
   * 生成练习序列
   */
  const generateSequence = (): string => {
    if (!currentLevel.value) return ''
    const keys = currentLevel.value.keys
    const [minLen, maxLen] = currentDifficultyConfig.value.sequenceLength
    const length = Math.floor(Math.random() * (maxLen - minLen + 1)) + minLen
    let seq = ''
    for (let i = 0; i < length; i++) {
      seq += keys[Math.floor(Math.random() * keys.length)]
    }
    return seq
  }

  /**
   * 开始练习
   */
  const startPractice = (): void => {
    if (!currentLevel.value) return
    
    sequence.value = generateSequence()
    currentIndex.value = 0
    correctCount.value = 0
    errorCount.value = 0
    startTime.value = Date.now()
    elapsedTime.value = 0
    keyStatus.value = {}
    isPracticing.value = true
  }

  /**
   * 重置练习状态
   */
  const resetPractice = (): void => {
    sequence.value = ''
    currentIndex.value = 0
    correctCount.value = 0
    errorCount.value = 0
    startTime.value = 0
    elapsedTime.value = 0
    keyStatus.value = {}
    isPracticing.value = false
  }

  /**
   * 更新计时器
   */
  const updateTimer = (): void => {
    if (isPracticing.value && startTime.value > 0) {
      elapsedTime.value = Date.now() - startTime.value
    }
  }

  /**
   * 处理正确按键
   */
  const handleCorrectKey = (key: string): void => {
    correctCount.value++
    keyStatus.value[key] = 'correct'
    setTimeout(() => {
      delete keyStatus.value[key]
    }, 300)
    currentIndex.value++
  }

  /**
   * 处理错误按键
   */
  const handleErrorKey = (key: string): void => {
    errorCount.value++
    keyStatus.value[key] = 'error'
    setTimeout(() => {
      delete keyStatus.value[key]
    }, 300)
  }

  /**
   * 回退到上一个字符
   */
  const backspace = (): void => {
    if (currentIndex.value > 0) {
      currentIndex.value--
    }
  }

  /**
   * 完成练习
   */
  const finishPractice = (): { accuracy: number; wpm: number; time: number; passed: boolean } => {
    isPracticing.value = false
    
    const finalAccuracy = accuracy.value
    const finalWpm = wpm.value
    const finalTime = elapsedTime.value
    const config = currentDifficultyConfig.value
    
    // 更新最佳成绩
    const levelId = currentLevel.value!.id
    const existing = bestScores.value[currentDifficulty.value]?.[levelId]
    if (!existing || finalAccuracy > existing.accuracy || (finalAccuracy === existing.accuracy && finalWpm > existing.wpm)) {
      if (!bestScores.value[currentDifficulty.value]) {
        bestScores.value[currentDifficulty.value] = {}
      }
      bestScores.value[currentDifficulty.value][levelId] = { 
        accuracy: finalAccuracy, 
        wpm: finalWpm, 
        time: finalTime 
      }
    }
    
    // 判断是否通关
    const passed = finalAccuracy >= config.accuracyThreshold && finalWpm >= config.wpmThreshold
    if (passed) {
      const nextLevelId = levelId + 1
      if (nextLevelId <= levels.value.length) {
        const unlocked = unlockedLevels.value[currentDifficulty.value]
        if (!unlocked.includes(nextLevelId)) {
          // 创建新数组触发响应式更新
          unlockedLevels.value[currentDifficulty.value] = [...unlocked, nextLevelId]
        }
      }
    }
    
    saveProgress()
    
    return { accuracy: finalAccuracy, wpm: finalWpm, time: finalTime, passed }
  }

  // ==================== 持久化 ====================

  /**
   * 保存进度到 localStorage
   */
  const saveProgress = (): void => {
    localStorage.setItem('typing_practice_unlocked', JSON.stringify(unlockedLevels.value))
    localStorage.setItem('typing_practice_scores', JSON.stringify(bestScores.value))
    localStorage.setItem('typing_practice_difficulty', currentDifficulty.value)
  }

  /**
   * 从 localStorage 加载进度
   */
  const loadProgress = (): void => {
    const unlocked = localStorage.getItem('typing_practice_unlocked')
    const scores = localStorage.getItem('typing_practice_scores')
    const difficulty = localStorage.getItem('typing_practice_difficulty')
    
    if (unlocked) {
      try {
        const unlockedData = JSON.parse(unlocked)
        if (Array.isArray(unlockedData)) {
          // 旧格式：转换为新格式
          unlockedLevels.value = {
            easy: unlockedData,
            medium: unlockedData,
            hard: unlockedData
          }
        } else {
          // 新格式：直接使用数组
          unlockedLevels.value = {
            easy: unlockedData.easy || [1],
            medium: unlockedData.medium || [1],
            hard: unlockedData.hard || [1]
          }
        }
      } catch {
        unlockedLevels.value = { easy: [1], medium: [1], hard: [1] }
      }
    }
    
    if (scores) {
      try {
        const scoresData = JSON.parse(scores)
        if (!scoresData.easy) {
          bestScores.value = { easy: scoresData, medium: {}, hard: {} }
        } else {
          bestScores.value = {
            easy: scoresData.easy || {},
            medium: scoresData.medium || {},
            hard: scoresData.hard || {}
          }
        }
      } catch {
        bestScores.value = { easy: {}, medium: {}, hard: {} }
      }
    }
    
    if (difficulty && difficultyLevels.value.some(d => d.id === difficulty)) {
      currentDifficulty.value = difficulty
    }
  }

  /**
   * 初始化 store
   */
  const initialize = (): void => {
    loadProgress()
    if (unlockedLevels.value[currentDifficulty.value].includes(1)) {
      currentLevel.value = levels.value[0]
    }
  }

  return {
    // 配置
    difficultyLevels,
    levels,
    
    // 状态
    currentDifficulty,
    currentLevel,
    unlockedLevels,
    bestScores,
    isPracticing,
    sequence,
    currentIndex,
    correctCount,
    errorCount,
    startTime,
    elapsedTime,
    keyStatus,
    
    // 计算属性
    currentDifficultyConfig,
    accuracy,
    wpm,
    currentTarget,
    highlightKeys,
    
    // 方法
    isLevelUnlocked,
    hasCompletedLevel,
    selectDifficulty,
    selectLevel,
    startPractice,
    resetPractice,
    updateTimer,
    handleCorrectKey,
    handleErrorKey,
    backspace,
    finishPractice,
    initialize
  }
})
