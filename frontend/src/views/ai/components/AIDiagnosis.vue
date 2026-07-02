<template>
  <div class="diagnosis-section">
    <div class="section-header">
      <h3 class="section-title">
        <el-icon><MagicStick /></el-icon>
        AI 智能诊断
      </h3>
    </div>

    <div class="diagnosis-content">
      <!-- 诊断结果 -->
      <div class="diagnosis-main">
        <div class="diagnosis-icon">
          <el-icon><Comment /></el-icon>
        </div>
        <div class="diagnosis-text">
          <h4 class="diagnosis-title">诊断结论</h4>
          <p class="diagnosis-message">{{ diagnosis || '暂无诊断数据' }}</p>
        </div>
      </div>

      <!-- 优势和不足 -->
      <div class="diagnosis-details">
        <div class="strengths" v-if="topStrengths && topStrengths.length > 0">
          <h5 class="detail-title">
            <el-icon class="success"><CircleCheck /></el-icon>
            优势
          </h5>
          <ul class="detail-list">
            <li v-for="(item, index) in topStrengths" :key="index">{{ item }}</li>
          </ul>
        </div>

        <div class="weaknesses" v-if="topWeaknesses && topWeaknesses.length > 0">
          <h5 class="detail-title">
            <el-icon class="warning"><Warning /></el-icon>
            待改进
          </h5>
          <ul class="detail-list">
            <li v-for="(item, index) in topWeaknesses" :key="index">{{ item }}</li>
          </ul>
        </div>
      </div>

      <!-- 推荐行动 -->
      <div class="recommended-action" v-if="recommendedAction">
        <div class="action-icon">
          <el-icon><Pointer /></el-icon>
        </div>
        <div class="action-content">
          <span class="action-label">推荐行动</span>
          <span class="action-text">{{ recommendedAction }}</span>
        </div>
        <el-button type="primary" @click="$emit('action-click')">
          立即开始
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import {
  MagicStick,
  Comment,
  CircleCheck,
  Warning,
  Pointer
} from '@element-plus/icons-vue'

defineProps({
  diagnosis: {
    type: String,
    default: ''
  },
  recommendedAction: {
    type: String,
    default: ''
  },
  topStrengths: {
    type: Array,
    default: () => []
  },
  topWeaknesses: {
    type: Array,
    default: () => []
  }
})

defineEmits(['action-click'])
</script>

<style scoped>
.diagnosis-section {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  margin-bottom: 24px;
}

.section-header {
  margin-bottom: 20px;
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

.diagnosis-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.diagnosis-main {
  display: flex;
  gap: 16px;
  padding: 20px;
  background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
  border-radius: 12px;
}

.diagnosis-icon {
  width: 48px;
  height: 48px;
  background: #3B82F6;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #FFFFFF;
  font-size: 24px;
  flex-shrink: 0;
}

.diagnosis-text {
  flex: 1;
}

.diagnosis-title {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #3B82F6;
}

.diagnosis-message {
  margin: 0;
  font-size: 15px;
  color: #1F2937;
  line-height: 1.6;
}

.diagnosis-details {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.detail-title {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 6px;
}

.detail-title .success {
  color: #10B981;
}

.detail-title .warning {
  color: #F59E0B;
}

.detail-list {
  margin: 0;
  padding-left: 20px;
  list-style: none;
}

.detail-list li {
  position: relative;
  padding: 8px 0;
  font-size: 14px;
  color: #4B5563;
  border-bottom: 1px dashed #E5E7EB;
}

.detail-list li:last-child {
  border-bottom: none;
}

.detail-list li::before {
  content: '•';
  position: absolute;
  left: -12px;
  color: #9CA3AF;
}

.recommended-action {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: #F0FDF4;
  border: 1px solid #BBF7D0;
  border-radius: 12px;
}

.action-icon {
  width: 40px;
  height: 40px;
  background: #10B981;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #FFFFFF;
  font-size: 20px;
  flex-shrink: 0;
}

.action-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.action-label {
  font-size: 12px;
  color: #059669;
  font-weight: 500;
}

.action-text {
  font-size: 14px;
  color: #065F46;
  font-weight: 500;
}

@media (max-width: 768px) {
  .diagnosis-details {
    grid-template-columns: 1fr;
  }

  .recommended-action {
    flex-direction: column;
    text-align: center;
  }

  .action-content {
    align-items: center;
  }
}
</style>
