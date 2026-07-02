import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '@/api'

export const useTypingStore = defineStore('typing', () => {
  const currentArticle = ref(null)
  const typedText = ref('')
  const startTime = ref(null)
  const isTyping = ref(false)
  const errorPositions = ref(new Set())
  const errorCount = ref(0)
  const progress = ref(0)
  const wpm = ref(0)
  const accuracy = ref(100)

  const setProgress = (val) => {
    progress.value = val
  }

  const setWpm = (val) => {
    wpm.value = val
  }

  const setAccuracy = (val) => {
    accuracy.value = val
  }

  const incrementErrorCount = () => {
    errorCount.value++
  }

  const setArticle = (article) => {
    currentArticle.value = article
    typedText.value = ''
    startTime.value = null
    isTyping.value = false
    errorPositions.value = new Set()
    errorCount.value = 0
    progress.value = 0
    wpm.value = 0
    accuracy.value = 100
  }

  const resetTyping = () => {
    typedText.value = ''
    startTime.value = null
    isTyping.value = false
    errorPositions.value = new Set()
    errorCount.value = 0
    progress.value = 0
    wpm.value = 0
    accuracy.value = 100
  }

  const stopTyping = () => {
    isTyping.value = false
  }

  const startTyping = () => {
    if (!startTime.value) {
      startTime.value = Date.now()
    }
    isTyping.value = true
  }

  const typeChar = (char) => {
    if (!currentArticle.value || !isTyping.value) return

    const expectedChar = currentArticle.value.content[typedText.value.length]
    
    if (char === expectedChar) {
      typedText.value += char
    } else {
      typedText.value += char
      errorPositions.value.add(typedText.value.length - 1)
    }
  }

  const deleteChar = () => {
    if (typedText.value.length > 0) {
      const lastPos = typedText.value.length - 1
      errorPositions.value.delete(lastPos)
      typedText.value = typedText.value.slice(0, -1)
    }
  }

  const submitScore = async () => {
    if (!currentArticle.value) return null
    
    const errorChars = []
    errorPositions.value.forEach(pos => {
      const expectedChar = currentArticle.value.content[pos]
      const existing = errorChars.find(e => e.char === expectedChar)
      if (existing) {
        existing.count++
      } else {
        errorChars.push({ char: expectedChar, count: 1 })
      }
    })

    try {
      const response = await api.typing.submitScore({
        article_id: currentArticle.value.id,
        test_type: currentArticle.value.lang,
        duration: Math.round((Date.now() - startTime.value) / 60000) || 1,
        wpm: wpm.value,
        accuracy: accuracy.value,
        error_chars: errorChars,
        typed_text: typedText.value
      })
      return response
    } catch (error) {
      throw error
    }
  }

  return {
    currentArticle,
    typedText,
    startTime,
    isTyping,
    errorPositions,
    errorCount,
    progress,
    wpm,
    accuracy,
    setArticle,
    startTyping,
    stopTyping,
    typeChar,
    deleteChar,
    resetTyping,
    setProgress,
    setWpm,
    setAccuracy,
    incrementErrorCount,
    submitScore
  }
})
