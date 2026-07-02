<template>
  <div class="typing-ai-page">
    <div class="typing-header">
      <div class="stats">
        <div class="stat-item">
          <span class="stat-value">{{ wpm }}</span>
          <span class="stat-label">WPM</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ accuracy }}%</span>
          <span class="stat-label">正确率</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ progress }}%</span>
          <span class="stat-label">进度</span>
        </div>
      </div>
    </div>

    <div class="typing-content">
      <div class="text-display">
        <span 
          v-for="(char, index) in aiText" 
          :key="index"
          :class="getCharClass(index)"
        >{{ char }}</span>
      </div>

      <textarea
        ref="typingArea"
        class="typing-area"
        placeholder="点击这里开始打字..."
        @input="handleInput"
        @keydown="handleKeyDown"
        :disabled="!isTyping"
      ></textarea>
    </div>

    <div class="typing-controls">
      <button v-if="!isTyping" @click="startTyping" class="btn-start">
        开始打字
      </button>
      <button v-else @click="finishTyping" class="btn-finish">
        完成测试
      </button>
    </div>

    <div v-if="showResult" class="result-modal">
      <div class="result-content">
        <h3>测试完成！</h3>
        <div class="result-stats">
          <div class="result-item">
            <span class="result-value">{{ wpm }}</span>
            <span class="result-label">WPM</span>
          </div>
          <div class="result-item">
            <span class="result-value">{{ accuracy }}%</span>
            <span class="result-label">正确率</span>
          </div>
        </div>
        <button @click="closeResult" class="btn-close">关闭</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'

const aiText = ref('')
const typedText = ref('')
const isTyping = ref(false)
const startTime = ref(null)
const errors = ref([])
const errorPositions = ref([])
const typingArea = ref(null)
const showResult = ref(false)

const wpm = computed(() => {
  if (!startTime.value || typedText.value.length === 0) return 0
  const minutes = (Date.now() - startTime.value) / 60000
  return Math.round((typedText.value.length / 5) / minutes)
})

const accuracy = computed(() => {
  if (typedText.value.length === 0) return 100
  const correctChars = typedText.value.length - errors.value.length
  return Math.round((correctChars / typedText.value.length) * 100)
})

const progress = computed(() => {
  if (!aiText.value) return 0
  return Math.round((typedText.value.length / aiText.value.length) * 100)
})

const getCharClass = (index) => {
  if (index < typedText.value.length) {
    if (errorPositions.value.includes(index)) {
      return 'error'
    }
    return 'correct'
  } else if (index === typedText.value.length && isTyping.value) {
    return 'current'
  }
  return ''
}

const handleInput = (event) => {
  const value = event.target.value
  const lastChar = value[value.length - 1]
  
  if (lastChar) {
    const expectedChar = aiText.value[typedText.value.length]
    
    if (lastChar === expectedChar) {
      typedText.value += lastChar
    } else {
      typedText.value += lastChar
      errors.value.push({ position: typedText.value.length - 1, expected: expectedChar, actual: lastChar })
      errorPositions.value.push(typedText.value.length - 1)
    }
    event.target.value = ''
  }
}

const handleKeyDown = (event) => {
  if (event.key === 'Backspace' && typedText.value.length > 0) {
    const lastPos = typedText.value.length - 1
    const errorIndex = errorPositions.value.indexOf(lastPos)
    if (errorIndex !== -1) {
      errorPositions.value.splice(errorIndex, 1)
      errors.value = errors.value.filter(e => e.position !== lastPos)
    }
    typedText.value = typedText.value.slice(0, -1)
    event.preventDefault()
  }
}

const startTyping = () => {
  if (!aiText.value) return
  if (!startTime.value) {
    startTime.value = Date.now()
  }
  isTyping.value = true
  nextTick(() => {
    typingArea.value?.focus()
  })
}

const finishTyping = () => {
  showResult.value = true
}

const closeResult = () => {
  showResult.value = false
  typedText.value = ''
  startTime.value = null
  isTyping.value = false
  errors.value = []
  errorPositions.value = []
}

onMounted(() => {
  aiText.value = sessionStorage.getItem('ai_generated_text') || '这是一段AI生成的练习文本。打字是一项非常有用的技能，可以帮助我们更高效地完成工作和学习。通过持续练习，每个人都可以成为打字高手。'
})
</script>

<style scoped>
.typing-ai-page {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

.typing-header {
  margin-bottom: 24px;
}

.stats {
  display: flex;
  justify-content: center;
  gap: 48px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 36px;
  font-weight: bold;
  color: #667eea;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.typing-content {
  background-color: white;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.text-display {
  font-size: 20px;
  line-height: 2;
  margin-bottom: 24px;
  min-height: 100px;
  white-space: pre-wrap;
  word-break: break-all;
}

.text-display span {
  transition: all 0.1s;
}

.text-display .correct {
  color: #10b981;
}

.text-display .error {
  color: #ef4444;
  background-color: #fee2e2;
}

.text-display .current {
  background-color: #fef3c7;
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0.3; }
}

.typing-area {
  width: 100%;
  height: 100px;
  padding: 16px;
  font-size: 18px;
  border: 2px solid #e0e0e0;
  border-radius: 10px;
  resize: none;
  outline: none;
}

.typing-area:focus {
  border-color: #667eea;
}

.typing-controls {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 24px;
}

.btn-start, .btn-finish {
  padding: 12px 32px;
  border: none;
  border-radius: 30px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-start {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-finish {
  background-color: #10b981;
  color: white;
}

.result-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
}

.result-content {
  background-color: white;
  border-radius: 20px;
  padding: 40px;
  text-align: center;
  max-width: 400px;
  width: 90%;
}

.result-content h3 {
  font-size: 24px;
  margin-bottom: 32px;
}

.result-stats {
  display: flex;
  justify-content: center;
  gap: 48px;
  margin-bottom: 32px;
}

.result-item {
  text-align: center;
}

.result-value {
  display: block;
  font-size: 48px;
  font-weight: bold;
  color: #667eea;
}

.result-label {
  font-size: 14px;
  color: #666;
}

.btn-close {
  padding: 10px 24px;
  background-color: #f0f0f0;
  border: none;
  border-radius: 20px;
  cursor: pointer;
}
</style>