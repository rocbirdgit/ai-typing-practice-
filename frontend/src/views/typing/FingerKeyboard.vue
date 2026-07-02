<template>
  <div class="finger-keyboard-game">
    <!-- 开始界面 -->
    <div v-if="gameState === 'idle'" class="start-screen">
      <div class="start-content">
        <h1 class="game-title">🎵 音符下落式指法练习</h1>
        <p class="game-subtitle">节奏反应型打字练习</p>
        
        <div class="mode-selector">
          <span class="selector-label">按键范围</span>
          <div class="mode-buttons">
            <button 
              :class="['mode-btn', { active: selectedMode === 'home' }]"
              @click="selectedMode = 'home'"
            >
              基准键区
            </button>
            <button 
              :class="['mode-btn', { active: selectedMode === 'full' }]"
              @click="selectedMode = 'full'"
            >
              全键盘
            </button>
          </div>
        </div>

        <div class="difficulty-selector">
          <span class="selector-label">难度选择</span>
          <div class="difficulty-buttons">
            <button 
              v-for="diff in difficulties" 
              :key="diff.id"
              :class="['diff-btn', { active: selectedDifficulty === diff.id }]"
              @click="selectedDifficulty = diff.id"
            >
              {{ diff.name }}
            </button>
          </div>
          <span class="difficulty-desc">{{ currentDifficultyConfig.desc }}</span>
        </div>

        <div class="high-score" v-if="localHighScore > 0">
          <span class="high-score-label">最高分</span>
          <span class="high-score-value">{{ localHighScore }}</span>
        </div>

        <button class="start-btn" @click="startGame">
          开始游戏
        </button>

        <p class="tips">💡 按 Esc 暂停游戏</p>
      </div>
    </div>

    <!-- 游戏界面 -->
    <div v-else-if="gameState === 'playing'" class="game-screen">
      <!-- 顶部状态栏 -->
      <div class="game-header">
        <div class="header-left">
          <div class="score-display">
            <span class="score-label">得分</span>
            <span class="score-value">{{ score }}</span>
          </div>
          <div class="combo-display" v-if="combo > 1">
            <span class="combo-value">{{ combo }}</span>
            <span class="combo-label">连击</span>
          </div>
        </div>
        <div class="header-center">
          <div class="multiplier" v-if="multiplier > 1">
            x{{ multiplier }}
          </div>
          <div class="speed-level">
            <span class="speed-label">速度</span>
            <span class="speed-value">{{ speedLevel }}</span>
          </div>
        </div>
        <div class="header-right">
          <div class="lives-display">
            <span 
              v-for="i in maxLives" 
              :key="i" 
              :class="['heart', { lost: i > lives }]"
            >
              ❤️
            </span>
          </div>
        </div>
      </div>

      <!-- 游戏主区域 -->
      <div 
        class="game-area" 
        ref="gameAreaRef"
        @keydown="handleKeyDown"
        tabindex="0"
        ref_mdp="gameArea"
      >
        <!-- 背景网格 -->
        <div class="game-background">
          <div class="grid-lines"></div>
          <div class="speed-lines" :style="{ '--speed': currentSpeed }"></div>
        </div>

        <!-- 轨道区域 -->
        <div class="tracks-container">
          <div 
            v-for="(track, index) in tracks" 
            :key="index"
            :class="['track', `track-${index}`]"
          >
            <!-- 移动中的字母音符 -->
            <div
              v-for="note in getNotesOnTrack(index)"
              :key="note.id"
              :class="['note', getNoteClass(note)]"
              :style="{ left: note.x + 'px' }"
            >
              <span class="note-char">{{ note.char }}</span>
              <div class="note-glow"></div>
            </div>
          </div>
        </div>

        <!-- 判定线 -->
        <div class="judgment-line" :style="{ left: judgmentLinePosition + 'px' }">
          <div class="judgment-line-inner"></div>
          <div class="judgment-zone-perfect" :style="{ left: -perfectZone + 'px', width: perfectZone + 'px' }"></div>
          <div class="judgment-zone-good" :style="{ left: -perfectZone - goodZone + 'px', width: goodZone + 'px' }"></div>
        </div>

        <!-- 打击特效层 -->
        <div class="effects-layer">
          <div
            v-for="effect in activeEffects"
            :key="effect.id"
            :class="['effect', effect.type]"
            :style="{ left: effect.x + 'px', top: effect.y + 'px' }"
          >
            <span class="effect-text">{{ effect.text }}</span>
          </div>
        </div>

        <!-- 当前目标高亮指示 -->
        <div 
          v-if="currentTargetNote"
          class="target-indicator"
          :style="{ left: currentTargetNote.x + 'px', top: currentTargetNote.y + 'px' }"
        >
        </div>
      </div>

      <!-- 连击特效提示 -->
      <div 
        v-if="showComboEffect" 
        class="combo-effect"
        :class="comboEffectClass"
      >
        {{ comboEffectText }}
      </div>

      <!-- 虚拟键盘 -->
      <div class="keyboard-section">
        <VirtualKeyboard
          ref="virtualKeyboardRef"
          :show-input-area="false"
          :show-stats="false"
          :disabled="true"
          :highlight-keys="highlightKeys"
          :current-target="currentTargetKey"
          :key-status="keyStatus"
        />
      </div>
    </div>

    <!-- 暂停界面 -->
    <div v-else-if="gameState === 'paused'" class="pause-screen">
      <div class="pause-content">
        <h2 class="pause-title">⏸️ 游戏暂停</h2>
        <div class="pause-stats">
          <div class="pause-stat">
            <span class="pause-stat-label">当前得分</span>
            <span class="pause-stat-value">{{ score }}</span>
          </div>
          <div class="pause-stat">
            <span class="pause-stat-label">最高连击</span>
            <span class="pause-stat-value">{{ maxCombo }}</span>
          </div>
        </div>
        <div class="pause-buttons">
          <button class="pause-btn continue" @click="resumeGame">继续游戏</button>
          <button class="pause-btn restart" @click="restartGame">重新开始</button>
          <button class="pause-btn quit" @click="quitGame">退出游戏</button>
        </div>
      </div>
    </div>

    <!-- 结束界面 -->
    <div v-else-if="gameState === 'ended'" class="end-screen">
      <div class="end-content">
        <h2 class="end-title">游戏结束</h2>
        
        <div class="final-score">
          <span class="final-score-label">最终得分</span>
          <span class="final-score-value">{{ score }}</span>
          <span v-if="isNewHighScore" class="new-record">🎉 新纪录！</span>
        </div>

        <div class="end-stats">
          <div class="end-stat">
            <span class="end-stat-value">{{ maxCombo }}</span>
            <span class="end-stat-label">最高连击</span>
          </div>
          <div class="end-stat">
            <span class="end-stat-value">{{ stats.perfect }}</span>
            <span class="end-stat-label">Perfect</span>
          </div>
          <div class="end-stat">
            <span class="end-stat-value">{{ stats.good }}</span>
            <span class="end-stat-label">Good</span>
          </div>
          <div class="end-stat">
            <span class="end-stat-value">{{ stats.miss }}</span>
            <span class="end-stat-label">Miss</span>
          </div>
        </div>

        <div class="accuracy-display">
          <span class="accuracy-label">总命中率</span>
          <span class="accuracy-value">{{ totalAccuracy }}%</span>
        </div>

        <!-- 按键失误热力图 -->
        <div class="miss-heatmap" v-if="Object.keys(missCountByKey).length > 0">
          <h3 class="heatmap-title">弱键提示</h3>
          <div class="heatmap-keys">
            <div 
              v-for="(count, key) in missCountByKey" 
              :key="key"
              :class="['heatmap-key', getHeatmapClass(count)]"
            >
              {{ key }}
            </div>
          </div>
        </div>

        <div class="end-buttons">
          <button class="end-btn restart" @click="restartGame">再来一局</button>
          <button class="end-btn quit" @click="quitGame">返回主页</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
/**
 * FingerKeyboard.vue - 音符下落式指法练习模块
 * 
 * @description
 * 节奏反应型打字练习游戏，字母像音符一样从左向右移动
 * 到达判定线时按下正确按键即可消除，支持 Perfect/Good/Miss 判定
 * 
 * @features
 * - 字母音符水平移动动画
 * - Perfect/Good/Miss 三档判定系统
 * - 连击与分数倍率系统
 * - 难度递进（速度加快、按键池扩展）
 * - 生命值系统
 * - 与虚拟键盘集成
 * - 本地存储最高分和弱键统计
 */
import { ref, reactive, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import VirtualKeyboard from './components/VirtualKeyboard.vue'

// ==================== 游戏配置 ====================

/** 基准键区按键池 */
const homeRowKeys = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
  'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
/** 全键盘字母按键池 */
const fullKeys = [
  //全部字母即数字、标点符号、功能键 
  'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
  'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z',
  '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.', ',', '!', '?', '-', '+', '=', '*', '/', '%', '^', '&', '#', '@', '!', ')', '(', '[', ']', '{', '}', '\\', '|', '_', '~', ' ', 'Tab', 'Enter', 'Shift', 'Ctrl', 'Alt', 'Command', 'Space', 'Fn', 'Backspace', 'Delete', 'CapsLock', 'NumLock', 'ScrollLock', 'Home', 'End', 'PageUp', 'PageDown', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Insert', 'Delete', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12'
]

/** 难度配置 */
const difficulties = [
  { id: 'easy', name: '简单', desc: '速度慢，仅基准键区', baseSpeed: 150, spawnInterval: 1200, keyPool: homeRowKeys },
  { id: 'normal', name: '普通', desc: '中等速度，基准键+上排', baseSpeed: 200, spawnInterval: 900, keyPool: ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', ...homeRowKeys] },
  { id: 'hard', name: '困难', desc: '速度快，全键盘', baseSpeed: 280, spawnInterval: 650, keyPool: fullKeys }
]

/** 游戏状态 */
const gameState = ref('idle') // idle | playing | paused | ended

/** 难度与模式选择 */
const selectedDifficulty = ref('normal')
const selectedMode = ref('home')

/** 当前难度配置 */
const currentDifficultyConfig = computed(() => {
  const diff = difficulties.find(d => d.id === selectedDifficulty.value) || difficulties[1]
  const pool = selectedMode.value === 'home' ? homeRowKeys : diff.keyPool
  return { ...diff, keyPool: pool }
})

/** 游戏区域引用 */
const gameAreaRef = ref(null)

/** 虚拟键盘引用 */
const virtualKeyboardRef = ref(null)

// ==================== 游戏状态 ====================

/** 分数 */
const score = ref(0)

/** 连击数 */
const combo = ref(0)
/** 最高连击 */
const maxCombo = ref(0)

/** 生命值 */
const maxLives = 5
const lives = ref(maxLives)

/** 当前倍率 */
const multiplier = computed(() => {
  if (combo.value >= 50) return 8
  if (combo.value >= 30) return 6
  if (combo.value >= 20) return 4
  if (combo.value >= 10) return 3
  if (combo.value >= 5) return 2
  return 1
})

/** 速度等级 */
const speedLevel = computed(() => {
  const level = Math.floor(score.value / 500) + 1
  return Math.min(level, 10)
})

/** 当前速度 */
const currentSpeed = computed(() => {
  const baseSpeed = currentDifficultyConfig.value.baseSpeed
  const levelBonus = (speedLevel.value - 1) * 15
  return baseSpeed + levelBonus
})

/** 生成间隔 */
const currentSpawnInterval = computed(() => {
  const base = currentDifficultyConfig.value.spawnInterval
  const levelBonus = (speedLevel.value - 1) * 50
  return Math.max(base - levelBonus, 400)
})

/** 游戏统计 */
const stats = reactive({
  perfect: 0,
  good: 0,
  miss: 0
})

/** 按键失误统计（用于热力图） */
const missCountByKey = reactive({})

/** 本地存储的最高分 */
const localHighScore = ref(0)

/** 是否是新纪录 */
const isNewHighScore = ref(false)

/** 总命中率 */
const totalAccuracy = computed(() => {
  const total = stats.perfect + stats.good + stats.miss
  if (total === 0) return 0
  return Math.round(((stats.perfect + stats.good) / total) * 100)
})

// ==================== 音符系统 ====================

/** 音符 ID 自增器 */
let noteIdCounter = 0

/** 活跃的音符数组 */
const notes = ref([])

/** 音符生成间隔定时器 */
let spawnTimer = null

/** 动画帧引用 */
let animationFrameId = null

/** 上次动画时间戳 */
let lastFrameTime = 0

/** 轨道配置 */
const tracks = [
  { id: 0, y: 80 },   // 上轨道
  { id: 1, y: 160 },   // 中轨道
  { id: 2, y: 240 }    // 下轨道
]

/** 判定线位置（从游戏区域左边缘算起的像素值） */
const judgmentLinePosition = ref(650)

/** Perfect 判定区宽度（像素） */
const perfectZone = 30

/** Good 判定区宽度（像素） */
const goodZone = 60

/** 判定线坐标 */
const judgmentX = computed(() => judgmentLinePosition.value)

/** 当前需要高亮的按键列表 */
const highlightKeys = computed(() => {
  const activeNotes = notes.value.filter(n => !n.removed && n.x >= judgmentX.value - goodZone && n.x <= judgmentX.value + perfectZone)
  if (activeNotes.length === 0) return []
  
  // 找出最接近判定线的音符对应的按键
  const closest = activeNotes.reduce((a, b) => {
    const distA = Math.abs(a.x - judgmentX.value)
    const distB = Math.abs(b.x - judgmentX.value)
    return distA < distB ? a : b
  })
  
  return [closest.char]
})

/** 当前目标按键 */
const currentTargetKey = computed(() => {
  return highlightKeys.value[0] || ''
})

/** 当前目标音符（用于高亮指示） */
const currentTargetNote = computed(() => {
  if (highlightKeys.value.length === 0) return null
  const key = highlightKeys.value[0]
  const activeNotes = notes.value.filter(n => !n.removed && n.char === key)
  if (activeNotes.length === 0) return null
  
  return activeNotes.reduce((a, b) => {
    const distA = Math.abs(a.x - judgmentX.value)
    const distB = Math.abs(b.x - judgmentX.value)
    return distA < distB ? a : b
  })
})

/** 虚拟键盘按键状态 */
const keyStatus = reactive({})

/** 特效数组 */
const activeEffects = ref([])

/** 连击特效显示 */
const showComboEffect = ref(false)
const comboEffectText = ref('')
const comboEffectClass = ref('')

/** 本地最高分加载 */
const loadHighScore = () => {
  try {
    const saved = localStorage.getItem('fingerGame_highScore')
    if (saved) {
      localHighScore.value = parseInt(saved, 10)
    }
  } catch (e) {
    console.warn('无法加载最高分:', e)
  }
}

/** 本地最高分保存 */
const saveHighScore = () => {
  try {
    localStorage.setItem('fingerGame_highScore', localHighScore.value.toString())
  } catch (e) {
    console.warn('无法保存最高分:', e)
  }
}

/** 加载弱键统计 */
const loadMissStats = () => {
  try {
    const saved = localStorage.getItem('fingerGame_missStats')
    if (saved) {
      const data = JSON.parse(saved)
      Object.keys(data).forEach(key => {
        missCountByKey[key] = data[key]
      })
    }
  } catch (e) {
    console.warn('无法加载失误统计:', e)
  }
}

/** 保存弱键统计 */
const saveMissStats = () => {
  try {
    localStorage.setItem('fingerGame_missStats', JSON.stringify(missCountByKey))
  } catch (e) {
    console.warn('无法保存失误统计:', e)
  }
}

// ==================== 游戏核心逻辑 ====================

/**
 * 获取指定轨道上的音符
 */
const getNotesOnTrack = (trackIndex) => {
  return notes.value.filter(n => n.trackIndex === trackIndex && !n.removed)
}

/**
 * 获取音符样式类
 */
const getNoteClass = (note) => {
  const classes = ['note']
  
  // 判断距离判定线的距离
  const distance = Math.abs(note.x - judgmentX.value)
  if (distance <= perfectZone) {
    classes.push('note-perfect')
  } else if (distance <= goodZone) {
    classes.push('note-good')
  }
  
  // 判断是否越过判定线
  if (note.x > judgmentX.value + perfectZone) {
    classes.push('note-missed')
  }
  
  return classes
}

/**
 * 生成新音符
 */
const spawnNote = () => {
  if (gameState.value !== 'playing') return
  
  const config = currentDifficultyConfig.value
  const char = config.keyPool[Math.floor(Math.random() * config.keyPool.length)]
  
  // 随机选择轨道（主要用中间轨道，上下轨道偶尔使用）
  let trackIndex = 1
  const rand = Math.random()
  if (rand < 0.15) trackIndex = 0
  else if (rand > 0.85) trackIndex = 2
  
  const note = {
    id: noteIdCounter++,
    char: char,
    x: -50, // 从左侧开始
    y: tracks[trackIndex].y,
    trackIndex: trackIndex,
    speed: currentSpeed.value,
    removed: false,
    createdAt: Date.now()
  }
  
  notes.value.push(note)
}

/**
 * 更新音符位置
 */
const updateNotes = (deltaTime) => {
  const dt = deltaTime / 1000 // 转换为秒
  
  notes.value.forEach(note => {
    if (note.removed) return
    note.x += note.speed * dt
    
    // 音符越过判定线过远，标记为错失
    if (note.x > judgmentX.value + goodZone + 20) {
      handleMiss(note)
    }
  })
  
  // 清理已移除的音符
  notes.value = notes.value.filter(n => !n.removed || n.x < -100)
}

/**
 * 处理 Perfect 判定
 */
const handlePerfect = (note) => {
  note.removed = true
  stats.perfect++
  combo.value++
  maxCombo.value = Math.max(maxCombo.value, combo.value)
  
  const baseScore = 100
  score.value += baseScore * multiplier.value
  
  // 添加特效
  addEffect(note.x, note.y, 'perfect', 'PERFECT!')
  showComboPopup('perfect')
  
  // 更新虚拟键盘状态
  keyStatus[note.char] = 'correct'
  setTimeout(() => {
    keyStatus[note.char] = ''
  }, 200)
  
  // 播放音效（如果有）
  playSound('perfect')
}

/**
 * 处理 Good 判定
 */
const handleGood = (note) => {
  note.removed = true
  stats.good++
  combo.value++
  maxCombo.value = Math.max(maxCombo.value, combo.value)
  
  const baseScore = 50
  score.value += baseScore * multiplier.value
  
  // 添加特效
  addEffect(note.x, note.y, 'good', 'GOOD!')
  showComboPopup('good')
  
  // 更新虚拟键盘状态
  keyStatus[note.char] = 'correct'
  setTimeout(() => {
    keyStatus[note.char] = ''
  }, 200)
  
  // 播放音效（如果有）
  playSound('good')
}

/**
 * 处理 Miss
 */
const handleMiss = (note) => {
  note.removed = true
  stats.miss++
  combo.value = 0
  lives.value--
  
  // 记录失误按键
  if (missCountByKey[note.char]) {
    missCountByKey[note.char]++
  } else {
    missCountByKey[note.char] = 1
  }
  saveMissStats()
  
  // 添加特效
  addEffect(note.x, note.y, 'miss', 'MISS')
  
  // 更新虚拟键盘状态
  keyStatus[note.char] = 'error'
  setTimeout(() => {
    keyStatus[note.char] = ''
  }, 300)
  
  // 播放音效（如果有）
  playSound('miss')
  
  // 检查游戏是否结束
  if (lives.value <= 0) {
    endGame()
  }
}

/**
 * 处理按键按下
 */
const handleKeyDown = (event) => {
  if (gameState.value !== 'playing') return
  
  // 处理暂停键
  if (event.key === 'Escape') {
    pauseGame()
    return
  }
  
  const key = event.key.toUpperCase()
  
  // 忽略特殊按键
  const ignoredKeys = ['SHIFT', 'CTRL', 'ALT', 'META', 'TAB', 'ENTER', 'CAPSLOCK', ' ']
  if (ignoredKeys.includes(key)) {
    event.preventDefault()
    return
  }
  
  // 只处理字母
  if (!/^[A-Z]$/.test(key)) return
  
  event.preventDefault()
  
  // 查找匹配的音符（未移除的、在判定区范围内的、距离判定线最近的）
  const matchingNotes = notes.value.filter(n => 
    !n.removed && 
    n.char === key &&
    n.x >= judgmentX.value - goodZone - 20 &&
    n.x <= judgmentX.value + perfectZone + 10
  )
  
  if (matchingNotes.length === 0) {
    // 没有匹配的音符，检查是否有该键的音符但不在判定区内
    const outOfRangeNotes = notes.value.filter(n => !n.removed && n.char === key)
    if (outOfRangeNotes.length > 0) {
      // 音符太远，算 Miss
      const closest = outOfRangeNotes.reduce((a, b) => {
        const distA = Math.abs(a.x - judgmentX.value)
        const distB = Math.abs(b.x - judgmentX.value)
        return distA < distB ? a : b
      })
      handleMiss(closest)
    }
    return
  }
  
  // 找出最接近判定线的音符
  const closest = matchingNotes.reduce((a, b) => {
    const distA = Math.abs(a.x - judgmentX.value)
    const distB = Math.abs(b.x - judgmentX.value)
    return distA < distB ? a : b
  })
  
  // 计算距离判定线的距离
  const distance = Math.abs(closest.x - judgmentX.value)
  
  if (distance <= perfectZone) {
    handlePerfect(closest)
  } else {
    handleGood(closest)
  }
}

/**
 * 添加打击特效
 */
const addEffect = (x, y, type, text) => {
  const effect = {
    id: Date.now() + Math.random(),
    x,
    y,
    type,
    text
  }
  activeEffects.value.push(effect)
  
  // 动画结束后移除
  setTimeout(() => {
    activeEffects.value = activeEffects.value.filter(e => e.id !== effect.id)
  }, 600)
}

/**
 * 显示连击弹出提示
 */
const showComboPopup = (type) => {
  if (combo.value >= 10) {
    comboEffectText.value = `${combo.value} COMBO!`
    comboEffectClass.value = type
    showComboEffect.value = true
    setTimeout(() => {
      showComboEffect.value = false
    }, 500)
  }
}

/**
 * 获取热力图样式类
 */
const getHeatmapClass = (count) => {
  if (count >= 10) return 'heat-high'
  if (count >= 5) return 'heat-medium'
  return 'heat-low'
}

/**
 * 播放音效（预留接口）
 */
const playSound = (type) => {
  // 预留：可使用 Web Audio API 或 HTML5 Audio 播放音效
  // 示例：const audio = new Audio(`/sounds/${type}.mp3`); audio.play();
  console.log(`[Sound] ${type}`)
}

// ==================== 游戏循环 ====================

/**
 * 游戏主循环
 */
const gameLoop = (timestamp) => {
  if (gameState.value !== 'playing') return
  
  if (!lastFrameTime) lastFrameTime = timestamp
  const deltaTime = timestamp - lastFrameTime
  lastFrameTime = timestamp
  
  // 更新音符位置
  updateNotes(deltaTime)
  
  // 继续循环
  animationFrameId = requestAnimationFrame(gameLoop)
}

/**
 * 启动音符生成定时器
 */
const startSpawnTimer = () => {
  const spawn = () => {
    if (gameState.value !== 'playing') return
    spawnNote()
    spawnTimer = setTimeout(spawn, currentSpawnInterval.value)
  }
  spawn()
}

// ==================== 游戏控制 ====================

/**
 * 开始游戏
 */
const startGame = async () => {
  // 重置游戏状态
  score.value = 0
  combo.value = 0
  maxCombo.value = 0
  lives.value = maxLives
  stats.perfect = 0
  stats.good = 0
  stats.miss = 0
  notes.value = []
  activeEffects.value = []
  Object.keys(keyStatus).forEach(k => delete keyStatus[k])
  isNewHighScore.value = false
  
  // 切换到游戏状态
  gameState.value = 'playing'
  
  // 等待 DOM 更新后聚焦游戏区域
  await nextTick()
  if (gameAreaRef.value) {
    gameAreaRef.value.focus()
  }
  
  // 启动游戏循环
  lastFrameTime = 0
  animationFrameId = requestAnimationFrame(gameLoop)
  
  // 启动音符生成
  startSpawnTimer()
}

/**
 * 暂停游戏
 */
const pauseGame = () => {
  if (gameState.value !== 'playing') return
  gameState.value = 'paused'
  
  // 停止动画和生成
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
    animationFrameId = null
  }
  if (spawnTimer) {
    clearTimeout(spawnTimer)
    spawnTimer = null
  }
}

/**
 * 继续游戏
 */
const resumeGame = () => {
  if (gameState.value !== 'paused') return
  gameState.value = 'playing'
  
  // 恢复游戏循环
  lastFrameTime = 0
  animationFrameId = requestAnimationFrame(gameLoop)
  
  // 恢复音符生成
  startSpawnTimer()
  
  // 聚焦游戏区域
  if (gameAreaRef.value) {
    gameAreaRef.value.focus()
  }
}

/**
 * 重新开始游戏
 */
const restartGame = () => {
  // 停止所有定时器
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
    animationFrameId = null
  }
  if (spawnTimer) {
    clearTimeout(spawnTimer)
    spawnTimer = null
  }
  
  // 开始新游戏
  startGame()
}

/**
 * 结束游戏
 */
const endGame = () => {
  gameState.value = 'ended'
  
  // 停止动画和生成
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
    animationFrameId = null
  }
  if (spawnTimer) {
    clearTimeout(spawnTimer)
    spawnTimer = null
  }
  
  // 检查新纪录
  if (score.value > localHighScore.value) {
    localHighScore.value = score.value
    isNewHighScore.value = true
    saveHighScore()
  }
}

/**
 * 退出游戏
 */
const quitGame = () => {
  // 停止所有定时器
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
    animationFrameId = null
  }
  if (spawnTimer) {
    clearTimeout(spawnTimer)
    spawnTimer = null
  }
  
  gameState.value = 'idle'
}

// ==================== 生命周期 ====================

/** 窗口失去焦点时自动暂停 */
const handleVisibilityChange = () => {
  if (document.hidden && gameState.value === 'playing') {
    pauseGame()
  }
}

/** 键盘事件监听（用于暂停） */
const handleGlobalKeyDown = (event) => {
  if (event.key === 'Escape') {
    if (gameState.value === 'playing') {
      pauseGame()
    } else if (gameState.value === 'paused') {
      resumeGame()
    }
  }
}

onMounted(() => {
  loadHighScore()
  loadMissStats()
  document.addEventListener('visibilitychange', handleVisibilityChange)
  window.addEventListener('keydown', handleGlobalKeyDown)
})

onUnmounted(() => {
  document.removeEventListener('visibilitychange', handleVisibilityChange)
  window.removeEventListener('keydown', handleGlobalKeyDown)
  
  // 清理定时器
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
  }
  if (spawnTimer) {
    clearTimeout(spawnTimer)
  }
})
</script>

<style scoped>
/* ==================== 基础布局 ==================== */
.finger-keyboard-game {
  width: 100%;
  min-height: 100vh;
  background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
  color: white;
  overflow: hidden;
}

/* ==================== 开始界面 ==================== */
.start-screen {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  padding: 20px;
}

.start-content {
  text-align: center;
  max-width: 500px;
  width: 100%;
}

.game-title {
  font-size: 42px;
  margin: 0 0 10px 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: none;
}

.game-subtitle {
  font-size: 18px;
  color: #a0a0a0;
  margin-bottom: 40px;
}

.mode-selector,
.difficulty-selector {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 20px;
  text-align: left;
}

.selector-label {
  display: block;
  font-size: 14px;
  color: #a0a0a0;
  margin-bottom: 12px;
}

.mode-buttons,
.difficulty-buttons {
  display: flex;
  gap: 10px;
}

.mode-btn,
.diff-btn {
  flex: 1;
  padding: 12px 20px;
  border: 2px solid rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  background: transparent;
  color: white;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.mode-btn:hover,
.diff-btn:hover {
  border-color: #667eea;
}

.mode-btn.active,
.diff-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: transparent;
}

.difficulty-desc {
  display: block;
  margin-top: 12px;
  font-size: 13px;
  color: #888;
}

.high-score {
  background: rgba(255, 215, 0, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 12px;
  padding: 15px 20px;
  margin-bottom: 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.high-score-label {
  color: #ffd700;
  font-size: 14px;
}

.high-score-value {
  font-size: 28px;
  font-weight: bold;
  color: #ffd700;
}

.start-btn {
  width: 100%;
  padding: 18px;
  font-size: 20px;
  font-weight: bold;
  border: none;
  border-radius: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  margin-bottom: 20px;
}

.start-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
}

.tips {
  color: #666;
  font-size: 14px;
}

/* ==================== 游戏界面 ==================== */
.game-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

/* 顶部状态栏 */
.game-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 30px;
  background: rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
}

.header-left,
.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.score-display,
.combo-display,
.lives-display {
  display: flex;
  align-items: center;
  gap: 8px;
}

.score-label,
.combo-label {
  font-size: 12px;
  color: #888;
}

.score-value {
  font-size: 32px;
  font-weight: bold;
  color: #667eea;
}

.combo-value {
  font-size: 28px;
  font-weight: bold;
  color: #f59e0b;
  animation: combo-pulse 0.5s infinite;
}

@keyframes combo-pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

.heart {
  font-size: 24px;
  transition: all 0.3s;
}

.heart.lost {
  opacity: 0.2;
  transform: scale(0.8);
}

.header-center {
  display: flex;
  align-items: center;
  gap: 20px;
}

.multiplier {
  font-size: 24px;
  font-weight: bold;
  color: #ef4444;
  text-shadow: 0 0 10px rgba(239, 68, 68, 0.5);
}

.speed-level {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 20px;
}

.speed-label {
  font-size: 12px;
  color: #888;
}

.speed-value {
  font-size: 18px;
  font-weight: bold;
  color: #10b981;
}

/* 游戏主区域 */
.game-area {
  flex: 1;
  position: relative;
  overflow: hidden;
  outline: none;
  cursor: none;
}

.game-background {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at 70% 50%, rgba(102, 126, 234, 0.1) 0%, transparent 50%);
}

.grid-lines {
  position: absolute;
  inset: 0;
  background-image: 
    linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px);
  background-size: 50px 50px;
}

.speed-lines {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    90deg,
    transparent 0%,
    transparent 60%,
    rgba(102, 126, 234, 0.1) 65%,
    rgba(102, 126, 234, 0.2) 70%,
    transparent 75%
  );
  animation: speed-line 2s linear infinite;
}

@keyframes speed-line {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

/* 轨道 */
.tracks-container {
  position: absolute;
  inset: 0;
}

.track {
  position: absolute;
  left: 0;
  right: 0;
  height: 60px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.track-0 { top: 60px; }
.track-1 { top: 140px; }
.track-2 { top: 220px; }

/* 音符 */
.note {
  position: absolute;
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  transform: translateY(-50%);
  transition: transform 0.1s, box-shadow 0.1s;
  box-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
}

.note-char {
  font-size: 24px;
  font-weight: bold;
  color: white;
  text-shadow: 0 0 5px rgba(0, 0, 0, 0.5);
}

.note-glow {
  position: absolute;
  inset: -5px;
  border-radius: 50%;
  border: 2px solid rgba(255, 255, 255, 0.3);
  animation: glow-pulse 1s infinite;
}

@keyframes glow-pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.5; }
}

.note-perfect {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  box-shadow: 0 0 30px rgba(255, 215, 0, 0.8);
}

.note-good {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.note-missed {
  opacity: 0.5;
}

/* 判定线 */
.judgment-line {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 4px;
  background: linear-gradient(180deg, #ef4444 0%, #f59e0b 50%, #ef4444 100%);
  box-shadow: 0 0 20px rgba(239, 68, 68, 0.8);
  z-index: 10;
}

.judgment-line-inner {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, transparent 0%, white 50%, transparent 100%);
  opacity: 0.8;
}

.judgment-zone-perfect {
  position: absolute;
  top: 0;
  bottom: 0;
  background: rgba(255, 215, 0, 0.2);
  border-right: 2px dashed rgba(255, 215, 0, 0.5);
}

.judgment-zone-good {
  position: absolute;
  top: 0;
  bottom: 0;
  background: rgba(102, 126, 234, 0.1);
  border-right: 2px dashed rgba(102, 126, 234, 0.3);
}

/* 特效层 */
.effects-layer {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 20;
}

.effect {
  position: absolute;
  transform: translate(-50%, -50%);
  animation: effect-pop 0.6s ease-out forwards;
}

.effect-text {
  font-size: 28px;
  font-weight: bold;
  text-shadow: 0 0 10px currentColor;
}

.effect.perfect .effect-text {
  color: #ffd700;
}

.effect.good .effect-text {
  color: #667eea;
}

.effect.miss .effect-text {
  color: #ef4444;
}

@keyframes effect-pop {
  0% { transform: translate(-50%, -50%) scale(0.5); opacity: 0; }
  20% { transform: translate(-50%, -50%) scale(1.2); opacity: 1; }
  100% { transform: translate(-50%, -100%) scale(1); opacity: 0; }
}

/* 连击特效 */
.combo-effect {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 64px;
  font-weight: bold;
  color: #ffd700;
  text-shadow: 0 0 30px rgba(255, 215, 0, 0.8);
  animation: combo-flash 0.5s ease-out forwards;
  z-index: 100;
  pointer-events: none;
}

.combo-effect.perfect {
  color: #ffd700;
}

.combo-effect.good {
  color: #667eea;
}

@keyframes combo-flash {
  0% { transform: translate(-50%, -50%) scale(0.5); opacity: 0; }
  30% { transform: translate(-50%, -50%) scale(1.3); opacity: 1; }
  100% { transform: translate(-50%, -50%) scale(1.5); opacity: 0; }
}

/* 目标指示器 */
.target-indicator {
  position: absolute;
  width: 60px;
  height: 60px;
  border: 3px solid rgba(255, 215, 0, 0.8);
  border-radius: 50%;
  transform: translateY(-50%);
  animation: target-ring 0.8s infinite;
  pointer-events: none;
}

@keyframes target-ring {
  0%, 100% { transform: translateY(-50%) scale(1); opacity: 1; }
  50% { transform: translateY(-50%) scale(1.2); opacity: 0.5; }
}

/* 键盘区域 */
.keyboard-section {
  padding: 10px 20px 20px;
  background: rgba(0, 0, 0, 0.2);
}

/* ==================== 暂停界面 ==================== */
.pause-screen,
.end-screen {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  padding: 20px;
}

.pause-content,
.end-content {
  text-align: center;
  max-width: 450px;
  width: 100%;
}

.pause-title,
.end-title {
  font-size: 36px;
  margin-bottom: 30px;
  color: #667eea;
}

.pause-stats {
  display: flex;
  justify-content: center;
  gap: 40px;
  margin-bottom: 30px;
}

.pause-stat {
  display: flex;
  flex-direction: column;
}

.pause-stat-label {
  font-size: 14px;
  color: #888;
}

.pause-stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #667eea;
}

.pause-buttons,
.end-buttons {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.pause-btn,
.end-btn {
  padding: 15px;
  border: none;
  border-radius: 12px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
}

.pause-btn.continue,
.end-btn.restart {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.pause-btn.restart {
  background: rgba(255, 255, 255, 0.1);
  color: white;
  border: 2px solid rgba(255, 255, 255, 0.2);
}

.pause-btn.quit,
.end-btn.quit {
  background: transparent;
  color: #888;
  border: 2px solid rgba(255, 255, 255, 0.1);
}

.pause-btn:hover,
.end-btn:hover {
  transform: translateY(-2px);
}

/* ==================== 结束界面 ==================== */
.final-score {
  margin-bottom: 30px;
}

.final-score-label {
  display: block;
  font-size: 14px;
  color: #888;
  margin-bottom: 10px;
}

.final-score-value {
  font-size: 72px;
  font-weight: bold;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.new-record {
  display: block;
  font-size: 20px;
  color: #ffd700;
  margin-top: 10px;
}

.end-stats {
  display: flex;
  justify-content: center;
  gap: 30px;
  margin-bottom: 25px;
}

.end-stat {
  display: flex;
  flex-direction: column;
}

.end-stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #667eea;
}

.end-stat-label {
  font-size: 12px;
  color: #888;
}

.accuracy-display {
  margin-bottom: 25px;
  padding: 15px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
}

.accuracy-label {
  font-size: 14px;
  color: #888;
}

.accuracy-value {
  font-size: 36px;
  font-weight: bold;
  color: #10b981;
}

/* 失误热力图 */
.miss-heatmap {
  margin-bottom: 30px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
}

.heatmap-title {
  font-size: 14px;
  color: #888;
  margin-bottom: 15px;
}

.heatmap-keys {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
}

.heatmap-key {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  font-weight: bold;
  font-size: 14px;
}

.heat-high {
  background: rgba(239, 68, 68, 0.3);
  color: #ef4444;
  border: 1px solid #ef4444;
}

.heat-medium {
  background: rgba(245, 158, 11, 0.3);
  color: #f59e0b;
  border: 1px solid #f59e0b;
}

.heat-low {
  background: rgba(255, 255, 255, 0.1);
  color: #888;
  border: 1px solid #666;
}
</style>
