import axios from 'axios'

const USER_ID_KEY = 'typing_user_id'

/**
 * 获取或创建用户 ID（游客用户
 * @returns {number|null}
 */
export const getUserId = () => {
  try {
    const id = localStorage.getItem(USER_ID_KEY)
    return id ? parseInt(id, 10) : null
  } catch {
    return null
  }
}

/**
 * 保存用户 ID
 * @param {number} userId 
 */
export const setUserId = (userId) => {
  try {
    localStorage.setItem(USER_ID_KEY, String(userId))
  } catch (e) {
    console.error('保存用户 ID 失败:', e)
  }
}

/**
 * 清除用户 ID
 */
export const clearUserId = () => {
  try {
    localStorage.removeItem(USER_ID_KEY)
  } catch (e) {
    console.error('清除用户 ID 失败:', e)
  }
}

const instance = axios.create({
  baseURL: '/api',
  timeout: 120000
})

/**
 * AI 专用 axios 实例，超时时间更长（适合本地大模型）
 * @description 本地大模型推理速度较慢，设置 10 分钟超时
 */
const aiInstance = axios.create({
  baseURL: '/api',
  timeout: 600000
})

// 请求拦截器：添加用户 ID 头
instance.interceptors.request.use(
  (config) => {
    const userId = getUserId()
    if (userId) {
      config.headers['x-user-id'] = userId
    }
    return config
  },
  (error) => Promise.reject(error)
)

aiInstance.interceptors.request.use(
  (config) => {
    const userId = getUserId()
    if (userId) {
      config.headers['x-user-id'] = userId
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器：检查并从响应中提取用户 ID 并保存
instance.interceptors.response.use(
  (response) => {
    // 检查响应头或响应数据中是否有 user_id
    const userId = response.headers['x-user-id'] || response.data?.user_id
    if (userId && !getUserId()) {
      setUserId(parseInt(userId, 10))
    }
    return response.data
  },
  (error) => {
    return Promise.reject(error)
  }
)

aiInstance.interceptors.response.use(
  (response) => {
    const userId = response.headers['x-user-id'] || response.data?.user_id
    if (userId && !getUserId()) {
      setUserId(parseInt(userId, 10))
    }
    return response.data
  },
  (error) => {
    return Promise.reject(error)
  }
)

export const api = {
  articles: {
    list: (params) => instance.get('/articles', { params }),
    create: (data) => instance.post('/articles', data),
    get: (id) => instance.get(`/articles/${id}`)
  },
  typing: {
    submitScore: (data) => instance.post('/typing/submit', data),
    getUserScores: (userId, params) => instance.get(`/typing/scores/user/${userId}`, { params }),
    getTodayRankings: (lang) => instance.get('/typing/rankings/today', { params: { lang } }),
    getWeekRankings: (lang) => instance.get('/typing/rankings/week', { params: { lang } }),
    getCompetitionRankings: (limit = 10) => instance.get('/typing/rankings/competition', { params: { limit } }),
    getMistakes: () => instance.get('/typing/mistakes')
  },
  ai: {
    generateText: (data) => aiInstance.post('/ai/generate-text', data),
    generateMistakeExercise: (data) => aiInstance.post('/ai/generate-mistake-exercise', data),
    rateDifficulty: (data) => aiInstance.post('/ai/rate-difficulty', data),
    getHint: (word) => aiInstance.get('/ai/hint', { params: { word } }),
    diagnosis: (data) => aiInstance.post('/ai/diagnosis', data),
    compare: (data) => aiInstance.post('/ai/compare', data),
    rewrite: (data) => aiInstance.post('/ai/rewrite', data),
    tts: (data) => aiInstance.post('/ai/tts', data),
    analyzeTyping: (data) => aiInstance.post('/ai/analyze-typing', data),
    generateExerciseFromMistakes: (data) => aiInstance.post('/ai/generate-exercise-from-mistakes', data),
    testConnection: (data) => aiInstance.post('/ai/test-connection', data),
    // 仪表盘相关 API
    getDashboard: () => instance.get('/ai/dashboard'),
    getDailyChallenge: () => instance.post('/ai/daily-challenge'),
    getMistakeWordcloud: () => instance.get('/ai/mistake-wordcloud'),
    getMockOpponent: (data) => instance.post('/ai/mock-opponent', data),
    getLearningPath: () => instance.get('/ai/learning-path')
  },
  competitions: {
    list: (params) => instance.get('/competitions', { params }),
    create: (data) => instance.post('/competitions', data),
    get: (id) => instance.get(`/competitions/${id}`),
    join: (id) => instance.post(`/competitions/${id}/join`),
    start: (id) => instance.post(`/competitions/${id}/start`)
  },
  pinyinPractice: {
    getStages: () => instance.get('/pinyin-practice/stages'),
    getExercises: (stage) => instance.get('/pinyin-practice/exercises', { params: { stage } }),
    createCustomExercise: (text) => instance.post('/pinyin-practice/exercises/custom', { text }),
    getValidChars: (syllable) => instance.get(`/pinyin-practice/valid_chars/${syllable}`)
  },
  listeningTyping: {
    getMaterials: (speed) => instance.get('/listening-typing/materials', { params: { speed } }),
    getMaterial: (id, speed) => instance.get(`/listening-typing/materials/${id}`, { params: { speed } }),
    getAudio: (id, speed) => `/api/listening-typing/audio/${id}/${speed}`,
    createMaterial: (data) => instance.post('/listening-typing/materials', data),
    deleteMaterial: (id) => instance.delete(`/listening-typing/materials/${id}`)
  }
}
