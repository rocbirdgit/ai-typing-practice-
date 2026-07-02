/**
 * AI 实验室状态管理
 * 
 * @description 管理 AI 教练中心的仪表盘数据，包括统计数据、雷达图、词云等
 */
import { defineStore } from 'pinia'
import { api } from '@/api'

export const useAiLabStore = defineStore('aiLab', {
  state: () => ({
    // 仪表盘数据
    dashboard: {
      level: 1,
      level_name: '入门',
      total_duration: 0,
      avg_wpm: 0,
      avg_accuracy: 0,
      total_practices: 0,
      radar: {
        speed: 0,
        accuracy: 0,
        stability: 0,
        technique: 0,
        endurance: 0
      },
      latest_trend: [],
      diagnosis: '',
      recommended_action: '',
      top_strengths: [],
      top_weaknesses: []
    },
    
    // 错误词云
    wordcloud: [],
    
    // 学习路径
    learningPath: {
      stages: [],
      total_articles: 0
    },
    
    // 每日挑战状态
    dailyChallenge: {
      article_id: null,
      title: '',
      content: '',
      challenge_date: '',
      already_completed: false
    },
    
    // 虚拟对手
    mockOpponent: {
      opponent_name: '',
      duration: 60,
      progress: []
    },
    
    // 加载状态
    loading: {
      dashboard: false,
      wordcloud: false,
      learningPath: false,
      dailyChallenge: false,
      mockOpponent: false
    },
    
    // 错误信息
    errors: {
      dashboard: null,
      wordcloud: null,
      learningPath: null,
      dailyChallenge: null,
      mockOpponent: null
    }
  }),
  
  getters: {
    // 判断今日挑战是否已完成
    hasCompletedTodayChallenge: (state) => {
      const today = new Date().toISOString().split('T')[0]
      return state.dailyChallenge?.challenge_date === today && state.dailyChallenge?.already_completed
    },
    
    // 获取雷达图数据
    radarData: (state) => state.dashboard?.radar || {
      speed: 0,
      accuracy: 0,
      stability: 0,
      technique: 0,
      endurance: 0
    },
    
    // 获取统计数据
    statsData: (state) => ({
      level: state.dashboard?.level ?? 1,
      levelName: state.dashboard?.level_name || '入门',
      totalDuration: state.dashboard?.total_duration ?? 0,
      avgWpm: state.dashboard?.avg_wpm ?? 0,
      avgAccuracy: state.dashboard?.avg_accuracy ?? 0,
      totalPractices: state.dashboard?.total_practices ?? 0,
      latestTrend: state.dashboard?.latest_trend || []
    }),
    
    // 获取诊断数据
    diagnosisData: (state) => ({
      diagnosis: state.dashboard?.diagnosis || '',
      recommendedAction: state.dashboard?.recommended_action || '',
      topStrengths: state.dashboard?.top_strengths || [],
      topWeaknesses: state.dashboard?.top_weaknesses || []
    })
  },
  
  actions: {
    /**
     * 获取仪表盘数据
     */
    async fetchDashboard() {
      this.loading.dashboard = true
      this.errors.dashboard = null
      
      try {
        const data = await api.ai.getDashboard()
        if (data) {
          // 合并数据，保留默认值
          this.dashboard = { ...this.dashboard, ...data }
          // 确保 radar 对象也正确合并
          if (data.radar) {
            this.dashboard.radar = { ...this.dashboard.radar, ...data.radar }
          }
        }
      } catch (error) {
        console.error('获取仪表盘数据失败:', error)
        this.errors.dashboard = error.message || '获取数据失败'
      } finally {
        this.loading.dashboard = false
      }
    },
    
    /**
     * 获取错误词云
     */
    async fetchWordCloud() {
      this.loading.wordcloud = true
      this.errors.wordcloud = null
      
      try {
        const data = await api.ai.getMistakeWordcloud()
        this.wordcloud = data?.data || []
      } catch (error) {
        console.error('获取错误词云失败:', error)
        this.errors.wordcloud = error.message || '获取数据失败'
      } finally {
        this.loading.wordcloud = false
      }
    },
    
    /**
     * 获取学习路径
     */
    async fetchLearningPath() {
      this.loading.learningPath = true
      this.errors.learningPath = null
      
      try {
        const data = await api.ai.getLearningPath()
        this.learningPath = data || { stages: [], total_articles: 0 }
      } catch (error) {
        console.error('获取学习路径失败:', error)
        this.errors.learningPath = error.message || '获取数据失败'
      } finally {
        this.loading.learningPath = false
      }
    },
    
    /**
     * 获取/生成每日挑战
     */
    async generateDailyChallenge() {
      this.loading.dailyChallenge = true
      this.errors.dailyChallenge = null
      
      try {
        const data = await api.ai.getDailyChallenge()
        this.dailyChallenge = data || {
          article_id: null,
          title: '',
          content: '',
          challenge_date: '',
          already_completed: false
        }
        return this.dailyChallenge
      } catch (error) {
        console.error('获取每日挑战失败:', error)
        this.errors.dailyChallenge = error.message || '获取挑战失败'
        throw error
      } finally {
        this.loading.dailyChallenge = false
      }
    },
    
    /**
     * 生成模拟对手
     * @param {string} difficulty - 难度: bronze/silver/gold/normal
     */
    async fetchMockOpponent(difficulty = 'normal') {
      this.loading.mockOpponent = true
      this.errors.mockOpponent = null
      
      try {
        const data = await api.ai.getMockOpponent({ difficulty })
        this.mockOpponent = data || {
          opponent_name: '',
          duration: 60,
          progress: []
        }
        return this.mockOpponent
      } catch (error) {
        console.error('生成模拟对手失败:', error)
        this.errors.mockOpponent = error.message || '生成失败'
        throw error
      } finally {
        this.loading.mockOpponent = false
      }
    },
    
    /**
     * 初始化所有数据
     */
    async initData() {
      await Promise.all([
        this.fetchDashboard(),
        this.fetchWordCloud(),
        this.fetchLearningPath()
      ])
    },
    
    /**
     * 重置状态
     */
    resetState() {
      this.dashboard = {
        level: 1,
        level_name: '入门',
        total_duration: 0,
        avg_wpm: 0,
        avg_accuracy: 0,
        total_practices: 0,
        radar: {
          speed: 0,
          accuracy: 0,
          stability: 0,
          technique: 0,
          endurance: 0
        },
        latest_trend: [],
        diagnosis: '',
        recommended_action: '',
        top_strengths: [],
        top_weaknesses: []
      }
      this.wordcloud = []
      this.learningPath = { stages: [], total_articles: 0 }
      this.dailyChallenge = {
        article_id: null,
        title: '',
        content: '',
        challenge_date: '',
        already_completed: false
      }
      this.mockOpponent = {
        opponent_name: '',
        duration: 60,
        progress: []
      }
      this.errors = {
        dashboard: null,
        wordcloud: null,
        learningPath: null,
        dailyChallenge: null,
        mockOpponent: null
      }
    }
  }
})
