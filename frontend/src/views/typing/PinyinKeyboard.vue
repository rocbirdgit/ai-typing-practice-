<template>
  <div class="pinyin-practice">
    <!-- Toast 提示 -->
    <div v-if="toast.show" class="toast" :class="toast.type">
      {{ toast.message }}
    </div>

    <!-- 阶段选择器 -->
    <div v-if="!isPracticing" class="stage-selector">
      <h1 class="title">拼音练习</h1>
      <p class="subtitle">看到拼音，用你的系统输入法打出正确的汉字</p>
      
      <div class="stages-grid">
        <div
          v-for="stage in stages"
          :key="stage.id"
          class="stage-card"
          @click="startPractice(stage.id)"
        >
          <h3>{{ stage.name }}</h3>
          <p>{{ stage.description }}</p>
        </div>
        
        <!-- 已保存的自定义练习列表 -->
        <div
          v-for="custom in savedCustoms"
          :key="custom.id"
          class="stage-card saved-custom-card"
          @click="startSavedCustom(custom)"
        >
          <div class="saved-custom-header">
            <h3>📝 {{ custom.name }}</h3>
            <button class="btn-delete-custom" @click.stop="deleteCustom(custom.id)" title="删除">×</button>
          </div>
          <p class="saved-custom-preview">{{ custom.text.slice(0, 30) }}{{ custom.text.length > 30 ? '...' : '' }}</p>
          <span class="saved-custom-date">{{ formatDate(custom.createdAt) }}</span>
        </div>
        
        <div
          class="stage-card custom-card"
          @click="openCustomModal()"
        >
          <h3>+ 自定义练习</h3>
          <p>输入你想练习的文本</p>
        </div>
      </div>
    </div>

    <!-- 自定义文本输入弹窗 -->
    <div v-if="showCustomInput" class="custom-modal" @click.self="closeCustomModal">
      <div class="custom-content">
        <h3>自定义练习文本</h3>
        <input
          v-model="customName"
          type="text"
          placeholder="练习名称（可选）"
          class="custom-name-input"
          maxlength="20"
        />
        <textarea
          v-model="customText"
          placeholder="请输入中文文本..."
          rows="5"
        ></textarea>
        <div class="custom-info">
          <span v-if="customText.length > 0">{{ customText.length }} 字</span>
        </div>
        <div class="custom-buttons">
          <button @click="closeCustomModal" class="btn-cancel">取消</button>
          <button @click="saveAndStartCustom" class="btn-confirm">保存并开始</button>
          <button @click="startCustomPracticeOnly" class="btn-quick">直接开始</button>
        </div>
      </div>
    </div>

    <!-- 练习界面 -->
    <div v-if="isPracticing" class="practice-area">
      <!-- 顶部状态栏 -->
      <div class="practice-header">
        <button @click="exitPractice" class="btn-back">← 返回</button>
        <div class="progress-info">
          <span>进度: {{ correctCount + wrongCount }} / {{ totalChars }}</span>
          <span>正确率: {{ totalChars > 0 ? Math.round((correctCount / (correctCount + wrongCount || 1)) * 100) : 0 }}%</span>
          <span>用时: {{ formatTime(elapsedTime) }}</span>
        </div>
      </div>

      <!-- 拼音提示区域 - 连续文本流布局 -->
      <div class="pinyin-prompt all-exercises">
        <div class="pinyin-line">
          <template v-for="(exercise, exIdx) in exercises" :key="exIdx">
            <template v-for="(py, charIdx) in exercise.prompt_pinyin" :key="`${exIdx}-${charIdx}`">
              <span
                class="pinyin-char"
                :class="{
                  'is-current': getGlobalIndex(exIdx, charIdx) === currentGlobalIndex,
                  'is-correct': getCharResult(exIdx, charIdx) === true,
                  'is-wrong': getCharResult(exIdx, charIdx) === false,
                  'is-punctuation': !py
                }"
              >
                <span class="pinyin-text">{{ py || '·' }}</span>
                <span class="hanzi-text">{{ exercise.answer_hanzi[charIdx] }}</span>
              </span>
            </template>
          </template>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-zone-wrapper">
        <div
          ref="inputZoneRef"
          class="input-zone"
          contenteditable="true"
          :data-placeholder="inputPlaceholder"
          @compositionstart="handleCompositionStart"
          @compositionend="handleCompositionEnd"
          @input="handleInput"
          @keydown="handleKeyDown"
        ></div>
        <div class="input-hint">
          <span v-if="currentGlobalIndex === 0">💡 请切换到中文输入法，开始连续打字</span>
          <span v-else-if="isAllDone">🎉 练习完成！</span>
          <span v-else>✅ 继续输入，已完成 {{ currentGlobalIndex }} / {{ totalChars }} 字</span>
        </div>
      </div>

      <!-- 控制按钮 -->
      <div class="practice-controls">
        <button v-if="currentGlobalIndex > 0" @click="clearAllInput" class="btn-clear">重新开始</button>
      </div>
    </div>

    <!-- 结果弹窗 -->
    <div v-if="showResult" class="result-modal-overlay">
      <div class="result-modal">
        <h2>练习完成！</h2>
        
        <div class="stats-grid">
          <div class="stat-item">
            <div class="stat-value correct">{{ practiceStats.correct }} / {{ practiceStats.total }}</div>
            <div class="stat-label">正确/总数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ practiceStats.accuracy }}%</div>
            <div class="stat-label">正确率</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ practiceStats.timePerChar }}秒/字</div>
            <div class="stat-label">速度</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ practiceStats.totalTime }}秒</div>
            <div class="stat-label">总用时</div>
          </div>
        </div>
        
        <div class="result-buttons">
          <button @click="exitPractice" class="btn-exit">返回选择</button>
          <button @click="restartStage" class="btn-restart">重新练习</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { api } from '@/api'
import { useLocalStorage, useToast, formatRelativeTime } from '@/composables/storage/useStorage'
import { sanitizePinyinText } from '@/utils/sanitize'

const STORAGE_KEY = 'pinyin_custom_exercises'

// 使用composables
const storage = useLocalStorage(STORAGE_KEY)
const { toast, showToast, cleanup: cleanupToast } = useToast()

// 状态
const stages = ref([])
const currentStage = ref('')
const isPracticing = ref(false)
const showCustomInput = ref(false)
const customText = ref('')
const customName = ref('')
const exercises = ref([])
const currentGlobalIndex = ref(0)
const charResults = ref({})
const inputZoneRef = ref(null)
const showResult = ref(false)
const practiceStats = ref({})
const startTime = ref(null)
const elapsedTime = ref(0)
const isComposing = ref(false)
const savedCustoms = ref([])
let timer = null
const validCharsCache = ref({})

/**
 * 从localStorage加载已保存的自定义练习列表
 */
const loadSavedCustoms = () => {
  savedCustoms.value = storage.getAll()
}

/**
 * 打开自定义练习弹窗
 */
const openCustomModal = () => {
  customText.value = ''
  customName.value = ''
  showCustomInput.value = true
}

/**
 * 关闭自定义练习弹窗
 */
const closeCustomModal = () => {
  showCustomInput.value = false
  customText.value = ''
  customName.value = ''
}

/**
 * 显示过滤警告信息
 */
const showFilterWarnings = (warnings) => {
  if (warnings && warnings.length > 0) {
    setTimeout(() => {
      showToast('已自动清理内容中的不安全元素', 'info')
    }, 500)
  }
}

/**
 * 保存自定义练习并立即开始练习
 */
const saveAndStartCustom = async () => {
  const contentResult = sanitizePinyinText(customText.value, 2000, 5)
  if (!contentResult.success) {
    showToast(contentResult.error || '请输入有效的练习文本', 'error')
    return
  }

  const sanitizedText = contentResult.text
  const sanitizedName = customName.value.trim() || `自定义练习 ${savedCustoms.value.length + 1}`
  
  const customItem = {
    id: storage.generateId(),
    name: sanitizedName,
    text: sanitizedText,
    createdAt: Date.now()
  }
  
  showFilterWarnings(contentResult.warnings)
  
  if (storage.save(customItem)) {
    loadSavedCustoms()
    showToast('已保存到我的练习', 'success')
    await startCustomPractice(sanitizedText)
    closeCustomModal()
  } else {
    showToast('保存失败，可能是存储空间不足', 'error')
  }
}

/**
 * 直接开始自定义练习（不保存到本地）
 */
const startCustomPracticeOnly = async () => {
  const contentResult = sanitizePinyinText(customText.value, 2000, 5)
  if (!contentResult.success) {
    showToast(contentResult.error || '请输入有效的练习文本', 'error')
    return
  }

  showFilterWarnings(contentResult.warnings)
  await startCustomPractice(contentResult.text)
  closeCustomModal()
}

/**
 * 开始已保存的自定义练习
 * @param {Object} custom - 已保存的自定义练习对象
 */
const startSavedCustom = async (custom) => {
  await startCustomPractice(custom.text)
}

/**
 * 删除自定义练习
 * @param {string} id - 要删除的练习ID
 */
const deleteCustom = (id) => {
  if (confirm('确定要删除这个自定义练习吗？')) {
    if (storage.remove(id)) {
      loadSavedCustoms()
      showToast('已删除', 'success')
    } else {
      showToast('删除失败', 'error')
    }
  }
}

/**
 * 格式化日期显示为相对时间
 */
const formatDate = formatRelativeTime

/**
 * 计算每道题的起始全局索引（前缀和）
 */
const exerciseOffsets = computed(() => {
  const offsets = [0]
  let total = 0
  for (const ex of exercises.value) {
    total += ex.answer_hanzi.length
    offsets.push(total)
  }
  return offsets
})

/**
 * 总字符数（含标点）
 */
const totalCharsAll = computed(() => {
  return exerciseOffsets.value[exerciseOffsets.value.length - 1] || 0
})

/**
 * 总汉字数（不含标点）
 */
const totalChars = computed(() => {
  let count = 0
  for (const ex of exercises.value) {
    for (const py of ex.prompt_pinyin) {
      if (py) count++
    }
  }
  return count
})

/**
 * 正确字数
 */
const correctCount = computed(() => {
  let count = 0
  for (const key in charResults.value) {
    if (charResults.value[key] === true) count++
  }
  return count
})

/**
 * 错误字数
 */
const wrongCount = computed(() => {
  let count = 0
  for (const key in charResults.value) {
    if (charResults.value[key] === false) count++
  }
  return count
})

/**
 * 是否全部完成
 */
const isAllDone = computed(() => {
  return currentGlobalIndex.value >= totalCharsAll.value
})

/**
 * 是否为基础阶段（支持同音字宽松判对）
 */
const isBasicStage = computed(() => ['basic_syllable', 'whole_syllable'].includes(currentStage.value))

/**
 * 输入框占位符
 */
const inputPlaceholder = computed(() => isBasicStage.value ? '输入同音字即可' : '请输入正确的汉字')

/**
 * 格式化时间显示
 */
const formatTime = (seconds) => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return mins > 0 ? `${mins}分${secs}秒` : `${secs}秒`
}

/**
 * 获取(exIdx, charIdx)对应的全局索引
 */
const getGlobalIndex = (exIdx, charIdx) => {
  return exerciseOffsets.value[exIdx] + charIdx
}

/**
 * 从全局索引反推(exIdx, charIdx)
 */
const getPositionFromGlobal = (globalIdx) => {
  for (let i = 0; i < exercises.value.length; i++) {
    const start = exerciseOffsets.value[i]
    const end = exerciseOffsets.value[i + 1]
    if (globalIdx >= start && globalIdx < end) {
      return { exIdx: i, charIdx: globalIdx - start }
    }
  }
  const lastExIdx = exercises.value.length - 1
  const lastCharIdx = (exercises.value[lastExIdx]?.answer_hanzi.length || 1) - 1
  return { exIdx: lastExIdx, charIdx: lastCharIdx }
}

/**
 * 获取某字符的判题结果
 */
const getCharResult = (exIdx, charIdx) => {
  const globalIdx = getGlobalIndex(exIdx, charIdx)
  return charResults.value[globalIdx]
}

/**
 * 判断某道题是否完成
 */
const isExerciseDone = (exIdx) => {
  const start = exerciseOffsets.value[exIdx]
  const end = exerciseOffsets.value[exIdx + 1]
  return currentGlobalIndex.value >= end
}

/**
 * 获取当前位置的目标信息
 */
const getCurrentTarget = () => {
  if (isAllDone.value) return null
  const { exIdx, charIdx } = getPositionFromGlobal(currentGlobalIndex.value)
  const exercise = exercises.value[exIdx]
  return {
    exIdx,
    charIdx,
    syllable: exercise.prompt_pinyin[charIdx],
    char: exercise.answer_hanzi[charIdx]
  }
}

/**
 * 初始化 - 获取阶段列表并加载本地保存的自定义练习
 */
onMounted(async () => {
  loadSavedCustoms()
  
  try {
    const res = await api.pinyinPractice.getStages()
    stages.value = res.stages
  } catch (error) {
    console.error('获取阶段列表失败:', error)
  }
})

/**
 * 开始练习（点击阶段卡片直接调用）
 */
const startPractice = async (stageId) => {
  if (!stageId) return
  
  currentStage.value = stageId
  
  try {
    const res = await api.pinyinPractice.getExercises(stageId)
    exercises.value = res.exercises
    resetPracticeState()
    isPracticing.value = true
    startTimer()
    
    nextTick(() => {
      inputZoneRef.value?.focus()
    })
  } catch (error) {
    console.error('获取练习题失败:', error)
    showToast('获取练习题失败，请重试', 'error')
  }
}

/**
 * 开始自定义练习
 * @param {string} text - 要练习的文本内容
 */
const startCustomPractice = async (text) => {
  // 对文本进行安全过滤（即使是从localStorage加载的内容）
  const contentResult = sanitizePinyinText(text, 2000, 5)
  if (!contentResult.success) {
    showToast(contentResult.error || '文本内容无效', 'error')
    return
  }

  const sanitizedText = contentResult.text
  
  try {
    const res = await api.pinyinPractice.createCustomExercise(sanitizedText)
    exercises.value = [res]
    currentStage.value = 'custom'
    resetPracticeState()
    isPracticing.value = true
    startTimer()
    
    nextTick(() => {
      inputZoneRef.value?.focus()
    })
  } catch (error) {
    console.error('转换自定义文本失败:', error)
    showToast('转换失败，请重试', 'error')
  }
}

/**
 * 重置练习状态
 */
const resetPracticeState = () => {
  currentGlobalIndex.value = 0
  charResults.value = {}
  showResult.value = false
}

/**
 * 开始计时
 */
const startTimer = () => {
  startTime.value = Date.now()
  elapsedTime.value = 0
  if (timer) clearInterval(timer)
  timer = setInterval(() => {
    elapsedTime.value = Math.floor((Date.now() - startTime.value) / 1000)
  }, 1000)
}

/**
 * 停止计时
 */
const stopTimer = () => {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

/**
 * 获取某音节的合法同音字（带缓存）
 */
const getValidCharsForSyllable = async (syllable) => {
  if (validCharsCache.value[syllable]) {
    return validCharsCache.value[syllable]
  }
  
  try {
    const res = await api.pinyinPractice.getValidChars(syllable)
    validCharsCache.value[syllable] = res.valid_chars
    return res.valid_chars
  } catch (error) {
    console.error('获取同音字失败:', error)
    return []
  }
}

/**
 * 处理输入法开始组合
 */
const handleCompositionStart = () => {
  isComposing.value = true
}

/**
 * 处理输入法组合结束（获取上屏文字）- 支持跨题连续输入
 */
const handleCompositionEnd = async (e) => {
  isComposing.value = false
  const text = e.data
  if (!text) return
  
  const chars = text.split('')
  
  for (const char of chars) {
    if (isAllDone.value) break
    
    const target = getCurrentTarget()
    if (!target) break
    
    let isCorrect = false
    
    if (!target.syllable) {
      isCorrect = true
    } else if (isBasicStage.value) {
      const validChars = await getValidCharsForSyllable(target.syllable)
      isCorrect = validChars.length > 0 ? validChars.includes(char) : char === target.char
    } else {
      isCorrect = char === target.char
    }
    
    charResults.value[currentGlobalIndex.value] = isCorrect
    currentGlobalIndex.value++
    
    if (isAllDone.value) {
      finishAll()
      break
    }
  }
  
  inputZoneRef.value.textContent = ''
  nextTick(() => {
    inputZoneRef.value?.focus()
    scrollToCurrentChar()
  })
}

/**
 * 处理输入事件（防止组合输入过程中误触发）
 */
const handleInput = (e) => {
  if (!isComposing.value && inputZoneRef.value.textContent.trim()) {
    inputZoneRef.value.textContent = ''
  }
}

/**
 * 自动滚动到当前输入字符位置
 */
const scrollToCurrentChar = () => {
  const pinyinLine = document.querySelector('.pinyin-line')
  if (!pinyinLine) return
  
  const currentChar = pinyinLine.querySelector('.is-current')
  if (!currentChar) return
  
  const scrollContainer = pinyinLine.parentElement
  const charRect = currentChar.getBoundingClientRect()
  const containerRect = scrollContainer.getBoundingClientRect()
  
  const scrollTop = scrollContainer.scrollTop
  const charTop = charRect.top - containerRect.top + scrollTop
  const charBottom = charTop + currentChar.offsetHeight
  
  const padding = 60
  
  if (charTop < scrollTop + padding) {
    scrollContainer.scrollTo({
      top: Math.max(0, charTop - padding),
      behavior: 'smooth'
    })
  } else if (charBottom > scrollTop + containerRect.height - padding) {
    scrollContainer.scrollTo({
      top: charBottom - containerRect.height + padding,
      behavior: 'smooth'
    })
  }
}

/**
 * 处理键盘事件（监听退格）
 */
const handleKeyDown = (e) => {
  if (e.key === 'Backspace' && !inputZoneRef.value.textContent.trim()) {
    e.preventDefault()
    handleBackspace()
  }
}

/**
 * 处理退格键 - 回退一个字符
 */
const handleBackspace = () => {
  if (currentGlobalIndex.value > 0) {
    currentGlobalIndex.value--
    delete charResults.value[currentGlobalIndex.value]
    nextTick(() => {
      inputZoneRef.value?.focus()
      scrollToCurrentChar()
    })
  }
}

/**
 * 清空所有输入，重新开始
 */
const clearAllInput = () => {
  resetPracticeState()
  inputZoneRef.value.textContent = ''
  startTimer()
  nextTick(() => {
    inputZoneRef.value?.focus()
    scrollToCurrentChar()
  })
}

/**
 * 完成全部练习，计算统计
 */
const finishAll = () => {
  stopTimer()
  
  let correct = 0
  let totalHanzi = 0
  
  for (let gIdx = 0; gIdx < totalCharsAll.value; gIdx++) {
    const { exIdx, charIdx } = getPositionFromGlobal(gIdx)
    const py = exercises.value[exIdx].prompt_pinyin[charIdx]
    if (py) {
      totalHanzi++
      if (charResults.value[gIdx] === true) {
        correct++
      }
    }
  }
  
  const accuracy = totalHanzi > 0 ? Math.round((correct / totalHanzi) * 100) : 0
  const timePerChar = totalHanzi > 0 ? (elapsedTime.value / totalHanzi).toFixed(1) : 0
  
  practiceStats.value = {
    correct,
    total: totalHanzi,
    accuracy,
    totalTime: elapsedTime.value,
    timePerChar
  }
  
  showResult.value = true
}

/**
 * 重新开始当前阶段
 */
const restartStage = () => {
  showResult.value = false
  resetPracticeState()
  startTimer()
  
  nextTick(() => {
    inputZoneRef.value?.focus()
    scrollToCurrentChar()
  })
}

/**
 * 退出练习
 */
const exitPractice = () => {
  stopTimer()
  isPracticing.value = false
  showResult.value = false
  showCustomInput.value = false
  resetPracticeState()
}

onUnmounted(() => {
  stopTimer()
  cleanupToast()
})
</script>

<style scoped>
.pinyin-practice {
  min-height: 100vh;
  background-color: #F9FAFB;
  padding: 24px;
  font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  overflow-y: auto;
}

/* ===== Toast 提示 ===== */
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

.toast.info {
  background-color: #EFF6FF;
  color: #2563EB;
  border: 1px solid #3B82F6;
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

/* ===== 已保存的自定义练习卡片 ===== */
.saved-custom-card {
  border-left: 4px solid #3B82F6;
  position: relative;
}

.saved-custom-card:hover {
  border-left-color: #2563EB;
}

.saved-custom-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.saved-custom-header h3 {
  font-size: 1rem;
  word-break: break-all;
  padding-right: 30px;
}

.btn-delete-custom {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: none;
  background: transparent;
  color: #9CA3AF;
  font-size: 1.25rem;
  line-height: 1;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  opacity: 0;
}

.saved-custom-card:hover .btn-delete-custom {
  opacity: 1;
}

.btn-delete-custom:hover {
  background-color: #FEF2F2;
  color: #EF4444;
}

.saved-custom-preview {
  color: #6B7280;
  font-size: 0.875rem;
  margin: 8px 0;
  line-height: 1.4;
  word-break: break-all;
}

.saved-custom-date {
  font-size: 0.75rem;
  color: #9CA3AF;
}

/* ===== 阶段选择器 ===== */
.stage-selector {
  max-width: 900px;
  margin: 0 auto;
  padding: 48px 24px;
}

.title {
  text-align: center;
  font-size: 2rem;
  color: #111827;
  margin-bottom: 8px;
  font-weight: 700;
}

.subtitle {
  text-align: center;
  color: #6B7280;
  font-size: 1rem;
  margin-bottom: 40px;
}

.stages-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
  margin-bottom: 40px;
}

.stage-card {
  background-color: #FFFFFF;
  border-radius: 12px;
  padding: 24px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid #E5E7EB;
}

.stage-card:hover {
  border-color: #3B82F6;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.1);
}

.stage-card h3 {
  font-size: 1.125rem;
  color: #111827;
  margin-bottom: 8px;
  font-weight: 600;
}

.stage-card p {
  color: #6B7280;
  font-size: 0.875rem;
  line-height: 1.5;
}

.custom-card {
  border: 2px dashed #E5E7EB;
  background-color: #FFFFFF;
}

.custom-card:hover {
  border-color: #3B82F6;
  border-style: dashed;
}

.custom-card h3 {
  color: #3B82F6;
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

.custom-content {
  background-color: #FFFFFF;
  border-radius: 12px;
  padding: 28px;
  width: 90%;
  max-width: 500px;
  border: 1px solid #E5E7EB;
}

.custom-content h3 {
  font-size: 1.25rem;
  margin-bottom: 20px;
  color: #111827;
  font-weight: 600;
}

.custom-name-input {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  font-size: 0.9375rem;
  margin-bottom: 12px;
  font-family: inherit;
  box-sizing: border-box;
}

.custom-name-input:focus {
  outline: none;
  border-color: #3B82F6;
}

.custom-content textarea {
  width: 100%;
  padding: 12px 14px;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  font-size: 0.9375rem;
  resize: vertical;
  margin-bottom: 8px;
  font-family: inherit;
}

.custom-content textarea:focus {
  outline: none;
  border-color: #3B82F6;
}

.custom-info {
  text-align: right;
  font-size: 0.8125rem;
  color: #9CA3AF;
  margin-bottom: 16px;
}

.custom-buttons {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.btn-cancel, .btn-confirm, .btn-quick {
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 0.9375rem;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}

.btn-cancel {
  background-color: #F3F4F6;
  color: #6B7280;
}

.btn-cancel:hover {
  background-color: #E5E7EB;
}

.btn-quick {
  background-color: #FFFFFF;
  color: #3B82F6;
  border: 1px solid #3B82F6;
}

.btn-quick:hover {
  background-color: #EFF6FF;
}

.btn-confirm {
  background-color: #3B82F6;
  color: white;
}

.btn-confirm:hover {
  background-color: #2563EB;
}

/* ===== 练习界面 ===== */
.practice-area {
  max-width: 900px;
  margin: 0 auto;
  padding: 24px;
}

.practice-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.btn-back {
  padding: 10px 20px;
  background-color: #FFFFFF;
  color: #6B7280;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9375rem;
  transition: all 0.2s;
}

.btn-back:hover {
  background-color: #F3F4F6;
  color: #111827;
}

.progress-info {
  display: flex;
  gap: 24px;
  color: #6B7280;
  font-size: 0.9375rem;
}

/* ===== 拼音提示区 - 连续文本流布局 ===== */
.pinyin-prompt.all-exercises {
  background-color: #FFFFFF;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #E5E7EB;
  max-height: 45vh;
  overflow-y: auto;
}

.pinyin-line {
  background-color: #F9FAFB;
  padding: 16px;
  border-radius: 8px;
  font-size: 15px;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-all;
  overflow-wrap: break-word;
  min-height: 50px;
  box-sizing: border-box;
  letter-spacing: -0.5px;
}

.pinyin-char {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  padding: 6px 8px;
  border-radius: 6px;
  transition: all 0.2s ease;
  min-width: 44px;
  vertical-align: middle;
}

.pinyin-char.is-current {
  background-color: #EFF6FF;
  transform: scale(1.08);
}

.pinyin-char.is-correct {
  background-color: #ECFDF5;
}

.pinyin-char.is-correct .pinyin-text,
.pinyin-char.is-correct .hanzi-text {
  color: #059669;
}

.pinyin-char.is-wrong {
  background-color: #FEF2F2;
}

.pinyin-char.is-wrong .pinyin-text,
.pinyin-char.is-wrong .hanzi-text {
  color: #DC2626;
  text-decoration: underline;
}

.pinyin-char.is-punctuation {
  opacity: 0.5;
}

.pinyin-text {
  font-size: 0.75rem;
  color: #3B82F6;
  font-weight: 500;
  margin-bottom: 2px;
}

.hanzi-text {
  font-size: 1.375rem;
  color: #111827;
  font-weight: 500;
}

/* ===== 输入区域 ===== */
.input-zone-wrapper {
  background-color: #FFFFFF;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  border: 1px solid #E5E7EB;
}

.input-zone {
  min-height: 70px;
  font-size: 1.75rem;
  border: 2px dashed #E5E7EB;
  border-radius: 8px;
  padding: 16px 20px;
  text-align: center;
  outline: none;
  transition: all 0.2s;
  cursor: text;
}

.input-zone:focus {
  border-color: #3B82F6;
  background-color: #EFF6FF;
}

.input-zone:empty::before {
  content: attr(data-placeholder);
  color: #9CA3AF;
  font-size: 1.125rem;
}

.input-hint {
  text-align: center;
  margin-top: 12px;
  color: #6B7280;
  font-size: 0.875rem;
}

/* ===== 控制按钮 ===== */
.practice-controls {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.btn-skip, .btn-clear {
  padding: 10px 24px;
  border-radius: 8px;
  font-size: 0.9375rem;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}

.btn-skip {
  background-color: #FFFFFF;
  color: #6B7280;
  border: 1px solid #E5E7EB;
}

.btn-skip:hover {
  background-color: #F3F4F6;
}

.btn-clear {
  background-color: #F59E0B;
  color: #FFFFFF;
}

.btn-clear:hover {
  background-color: #D97706;
}

/* ===== 结果弹窗 ===== */
.result-modal-overlay {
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

.result-modal {
  background-color: #FFFFFF;
  border-radius: 16px;
  padding: 32px;
  width: 90%;
  max-width: 500px;
  text-align: center;
  border: 1px solid #E5E7EB;
}

.result-modal h2 {
  font-size: 1.5rem;
  color: #111827;
  margin-bottom: 24px;
  font-weight: 600;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-item {
  background-color: #F9FAFB;
  border-radius: 10px;
  padding: 16px;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #111827;
  margin-bottom: 4px;
}

.stat-value.correct {
  color: #059669;
}

.stat-label {
  color: #6B7280;
  font-size: 0.8125rem;
}

.result-buttons {
  display: flex;
  gap: 12px;
  justify-content: center;
  flex-wrap: wrap;
}

.result-buttons button {
  padding: 10px 24px;
  border-radius: 8px;
  font-size: 0.9375rem;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}

.btn-exit {
  background-color: #F3F4F6;
  color: #6B7280;
}

.btn-exit:hover {
  background-color: #E5E7EB;
}

.btn-restart {
  background-color: #3B82F6;
  color: white;
}

.btn-restart:hover {
  background-color: #2563EB;
}

.btn-next {
  background-color: #3B82F6;
  color: white;
}

.btn-next:hover {
  background-color: #2563EB;
}

/* 响应式 */
@media (max-width: 600px) {
  .title {
    font-size: 1.5rem;
  }
  
  .stages-grid {
    grid-template-columns: 1fr;
  }
  
  .progress-info {
    gap: 10px;
    font-size: 0.8125rem;
    flex-wrap: wrap;
    justify-content: flex-end;
  }
  
  .pinyin-line {
    padding: 12px;
    font-size: 14px;
  }
  
  .pinyin-char {
    min-width: 36px;
    padding: 4px 6px;
  }
  
  .hanzi-text {
    font-size: 1.125rem;
  }
  
  .pinyin-text {
    font-size: 0.6875rem;
  }
  
  .input-zone {
    font-size: 1.375rem;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
