<template>
  <div class="quick-actions">
    <div class="section-header">
      <h3 class="section-title">
        <el-icon><Grid /></el-icon>
        快捷功能
      </h3>
    </div>

    <div class="actions-grid">
      <!-- 智能生成练习 -->
      <div class="action-card" @click="$emit('generate-exercise')">
        <div class="card-icon generate">
          <el-icon><MagicStick /></el-icon>
        </div>
        <div class="card-content">
          <h4 class="card-title">智能生成练习</h4>
          <p class="card-desc">根据你的错误生成针对性练习</p>
        </div>
        <div class="card-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>

      <!-- 每日挑战 -->
      <div class="action-card" @click="$emit('daily-challenge')">
        <div class="card-icon challenge">
          <el-icon><Calendar /></el-icon>
        </div>
        <div class="card-content">
          <h4 class="card-title">每日挑战</h4>
          <p class="card-desc">
            {{ hasCompletedToday ? '今日已完成' : '每日限一次' }}
          </p>
        </div>
        <div class="card-badge" v-if="hasCompletedToday">
          <el-icon><CircleCheck /></el-icon>
        </div>
        <div class="card-arrow" v-else>
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>

      <!-- 虚拟对手 -->
      <div class="action-card" @click="$emit('mock-opponent')">
        <div class="card-icon opponent">
          <el-icon><UserFilled /></el-icon>
        </div>
        <div class="card-content">
          <h4 class="card-title">虚拟对手</h4>
          <p class="card-desc">与不同难度的 AI 对手比拼</p>
        </div>
        <div class="card-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>

      <!-- 学习路径 -->
      <div class="action-card" @click="$emit('learning-path')">
        <div class="card-icon path">
          <el-icon><Guide /></el-icon>
        </div>
        <div class="card-content">
          <h4 class="card-title">学习路径</h4>
          <p class="card-desc">分阶段系统化提升</p>
        </div>
        <div class="card-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import {
  Grid,
  MagicStick,
  Calendar,
  UserFilled,
  Guide,
  ArrowRight,
  CircleCheck
} from '@element-plus/icons-vue'

defineProps({
  hasCompletedToday: {
    type: Boolean,
    default: false
  }
})

defineEmits([
  'generate-exercise',
  'daily-challenge',
  'mock-opponent',
  'learning-path'
])
</script>

<style scoped>
.quick-actions {
  margin-bottom: 24px;
}

.section-header {
  margin-bottom: 16px;
}

.section-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  display: flex;
  align-items: center;
  gap: 8px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.action-card {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  position: relative;
}

.action-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.card-icon {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26px;
  flex-shrink: 0;
}

.card-icon.generate {
  background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%);
  color: #FFFFFF;
}

.card-icon.challenge {
  background: linear-gradient(135deg, #F59E0B 0%, #EF4444 100%);
  color: #FFFFFF;
}

.card-icon.opponent {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: #FFFFFF;
}

.card-icon.path {
  background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%);
  color: #FFFFFF;
}

.card-content {
  flex: 1;
  min-width: 0;
}

.card-title {
  margin: 0 0 4px 0;
  font-size: 15px;
  font-weight: 600;
  color: #111827;
}

.card-desc {
  margin: 0;
  font-size: 13px;
  color: #9CA3AF;
}

.card-arrow {
  color: #D1D5DB;
  font-size: 18px;
  transition: transform 0.2s;
}

.action-card:hover .card-arrow {
  transform: translateX(4px);
  color: #3B82F6;
}

.card-badge {
  width: 28px;
  height: 28px;
  background: #10B981;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #FFFFFF;
  font-size: 16px;
}

@media (max-width: 768px) {
  .actions-grid {
    grid-template-columns: 1fr;
  }

  .action-card {
    padding: 16px;
  }

  .card-icon {
    width: 44px;
    height: 44px;
    font-size: 22px;
  }
}
</style>
