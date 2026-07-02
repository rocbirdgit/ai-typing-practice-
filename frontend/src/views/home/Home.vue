<template>
  <div class="home-page">
    <section class="hero-section">
      <div class="hero-content">
        <h1>智练打字</h1>
        <p>提升你的打字速度，成为键盘上的王者</p>
        <div class="hero-buttons">
          <el-button type="primary" size="large" @click="$router.push('/typing')">开始打字测试</el-button>
          <el-button size="large" @click="$router.push('/ai-lab')">体验AI功能</el-button>
        </div>
      </div>
    </section>

    <section class="features-section">
      <h2>核心功能</h2>
      <div class="features-grid">
        <el-card class="feature-card" shadow="hover" @click="$router.push('/typing')">
          <div class="feature-icon">⌨️</div>
          <h3>中英文打字测试</h3>
          <p>支持英文和中文打字测试，实时计算WPM/CPM和正确率</p>
        </el-card>
        <el-card class="feature-card" shadow="hover" @click="$router.push('/competition')">
          <div class="feature-icon">🏆</div>
          <h3>竞赛模式</h3>
          <p>创建房间邀请好友，实时同步排名，争夺打字冠军</p>
        </el-card>
        <el-card class="feature-card" shadow="hover" @click="$router.push('/keyboard/basic')">
          <div class="feature-icon">📚</div>
          <h3>键位练习</h3>
          <p>从基础键位到五笔练习，全面提升打字技能</p>
        </el-card>
        <el-card class="feature-card" shadow="hover" @click="$router.push('/ai-lab')">
          <div class="feature-icon">🤖</div>
          <h3>AI智能辅助</h3>
          <p>AI生成文章、错题练习、深度分析报告</p>
        </el-card>
      </div>
    </section>

    <section class="rankings-preview">
      <h2>今日排行榜</h2>
      <el-tabs v-model="activeTab" type="card" class="rank-tabs">
        <el-tab-pane label="中文" name="cn"></el-tab-pane>
        <el-tab-pane label="英文" name="en"></el-tab-pane>
      </el-tabs>
      <div class="ranking-list">
        <div v-for="(item, index) in rankings" :key="index" class="ranking-item">
          <span class="rank" :class="{ gold: index === 0, silver: index === 1, bronze: index === 2 }">
            {{ index + 1 }}
          </span>
          <span class="user">{{ item.user?.nickname || '匿名用户' }}</span>
          <span class="wpm">{{ item.wpm }} WPM</span>
          <span class="accuracy">{{ item.accuracy }}%</span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { api } from '@/api'

const activeTab = ref('cn')
const rankings = ref([])

const loadRankings = async () => {
  try {
    rankings.value = await api.typing.getTodayRankings(activeTab.value)
  } catch (error) {
    console.error('加载排行榜失败:', error)
  }
}

onMounted(loadRankings)
watch(activeTab, loadRankings)
</script>

<style scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 24px;
  position: relative;
}

.home-page::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #FFFFFF;
  background-image: radial-gradient(circle, rgba(209, 213, 219, 0.2) 1px, transparent 1px);
  background-size: 24px 24px;
  z-index: -1;
}

.hero-section {
  background: linear-gradient(to bottom, #FFFFFF 0%, #EFF6FF 100%);
  border-radius: 16px;
  padding: 72px 48px;
  text-align: center;
  margin-bottom: 56px;
  box-shadow: 0 4px 20px rgba(59, 130, 246, 0.06);
  border: 1px solid #E5E7EB;
  position: relative;
  overflow: hidden;
}

.hero-section::after {
  content: '';
  position: absolute;
  top: -100px;
  right: -100px;
  width: 400px;
  height: 400px;
  border-radius: 50%;
  background-color: rgba(59, 130, 246, 0.05);
}

.hero-content h1 {
  font-size: 3.2rem;
  font-weight: 800;
  color: #111827;
  margin-bottom: 16px;
  letter-spacing: -0.02em;
}

.hero-content p {
  font-size: 1.125rem;
  font-weight: 400;
  color: #4B5563;
  margin-bottom: 36px;
}

.hero-buttons {
  display: flex;
  gap: 16px;
  justify-content: center;
}

.features-section {
  margin-bottom: 56px;
}

.features-section h2 {
  text-align: center;
  font-size: 1.5rem;
  font-weight: 600;
  margin-bottom: 32px;
  color: #111827;
  position: relative;
  display: inline-block;
  width: 100%;
}

.features-section h2::after {
  content: '';
  position: absolute;
  bottom: -8px;
  left: 50%;
  transform: translateX(-50%);
  width: 40px;
  height: 4px;
  background-color: #3B82F6;
  border-radius: 2px;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.feature-card {
  text-align: center;
  background-color: #FFFFFF;
  border-radius: 16px;
  padding: 28px 20px;
  border: 1px solid #E5E7EB;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
  cursor: pointer;
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background-color: #3B82F6;
}

.feature-card:nth-child(2)::before {
  background-color: #059669;
}

.feature-card:nth-child(3)::before {
  background-color: #F59E0B;
}

.feature-card:nth-child(4)::before {
  background-color: #8B5CF6;
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(59, 130, 246, 0.12);
  border-color: #3B82F6;
}

.feature-icon {
  font-size: 2.5rem;
  margin-bottom: 16px;
}

.feature-card h3 {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 8px;
  color: #111827;
}

.feature-card p {
  font-size: 0.875rem;
  color: #4B5563;
  line-height: 1.6;
}

.rankings-preview {
  background-color: #FFFFFF;
  border-radius: 16px;
  padding: 32px;
  border: 1px solid #E5E7EB;
}

.rankings-preview h2 {
  font-size: 1.25rem;
  font-weight: 600;
  margin-bottom: 24px;
  color: #111827;
  position: relative;
}

.rankings-preview h2::after {
  content: '';
  position: absolute;
  bottom: -8px;
  left: 0;
  width: 40px;
  height: 4px;
  background-color: #3B82F6;
  border-radius: 2px;
}

.rank-tabs {
  margin-bottom: 24px;
}

.ranking-item {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  border-radius: 12px;
  transition: all 0.15s ease;
  border-left: 3px solid transparent;
}

.ranking-item:hover {
  background-color: #F3F4F6;
  border-left-color: #3B82F6;
}

.rank {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background-color: #F3F4F6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  margin-right: 16px;
  font-size: 1.2rem;
  color: #6B7280;
}

.rank.gold {
  background-color: #FEF3C7;
  color: #F59E0B;
}

.rank.silver {
  background-color: #F3F4F6;
  color: #9CA3AF;
}

.rank.bronze {
  background-color: #FDE6D3;
  color: #D97706;
}

.user {
  flex: 1;
  font-weight: 500;
  color: #111827;
  font-size: 0.9375rem;
}

.wpm, .accuracy {
  margin-left: 24px;
  font-weight: 700;
  color: #3B82F6;
  font-size: 0.9375rem;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.wpm span, .accuracy span {
  font-size: 0.75rem;
  font-weight: 400;
  color: #9CA3AF;
  margin-top: 2px;
}

@media (max-width: 768px) {
  .home-page {
    padding: 24px 16px;
  }

  .hero-section {
    padding: 48px 24px;
  }

  .hero-content h1 {
    font-size: 2rem;
  }

  .hero-content p {
    font-size: 1rem;
  }

  .features-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .ranking-item {
    padding: 14px 16px;
  }

  .wpm, .accuracy {
    margin-left: 12px;
    font-size: 0.875rem;
  }

  .rank {
    width: 32px;
    height: 32px;
    font-size: 1rem;
  }
}

@media (max-width: 480px) {
  .features-grid {
    grid-template-columns: 1fr;
  }

  .hero-buttons {
    flex-direction: column;
    align-items: center;
  }

  .hero-content h1 {
    font-size: 1.75rem;
  }

  .hero-section::after {
    width: 250px;
    height: 250px;
    top: -60px;
    right: -60px;
  }
}
</style>