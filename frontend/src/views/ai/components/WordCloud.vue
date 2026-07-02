<template>
  <div class="wordcloud-section">
    <div class="section-header">
      <h3 class="section-title">
        <el-icon><Histogram /></el-icon>
        高频错误字符
      </h3>
      <span class="section-tip">点击字符可查看详情</span>
    </div>

    <div class="wordcloud-container" v-if="data && data.length > 0">
      <span
        v-for="(item, index) in data"
        :key="index"
        class="word-item"
        :class="getSizeClass(item.value)"
        :style="{ color: getColor(index) }"
        @click="handleItemClick(item)"
      >
        {{ item.name }}
        <span class="word-count">{{ item.value }}</span>
      </span>
    </div>

    <div class="empty-state" v-else>
      <el-icon class="empty-icon"><DocumentDelete /></el-icon>
      <p>暂无错误记录</p>
      <span>完成更多练习后，这里将展示你的高频错误</span>
    </div>
  </div>
</template>

<script setup>
import { Histogram, DocumentDelete } from '@element-plus/icons-vue'

const props = defineProps({
  data: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['item-click'])

const colors = [
  '#EF4444', '#F97316', '#F59E0B', '#EAB308',
  '#84CC16', '#22C55E', '#10B981', '#14B8A6',
  '#06B6D4', '#0EA5E9', '#3B82F6', '#6366F1',
  '#8B5CF6', '#A855F7', '#D946EF', '#EC4899'
]

/**
 * 根据错误次数获取大小类
 */
const getSizeClass = (count) => {
  if (count >= 20) return 'size-xl'
  if (count >= 10) return 'size-lg'
  if (count >= 5) return 'size-md'
  return 'size-sm'
}

/**
 * 获取颜色
 */
const getColor = (index) => {
  return colors[index % colors.length]
}

/**
 * 处理点击
 */
const handleItemClick = (item) => {
  emit('item-click', item)
}
</script>

<style scoped>
.wordcloud-section {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  margin-bottom: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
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

.section-tip {
  font-size: 12px;
  color: #9CA3AF;
}

.wordcloud-container {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
  align-items: center;
  padding: 20px;
  background: #F9FAFB;
  border-radius: 12px;
  min-height: 150px;
}

.word-item {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s;
  padding: 8px 12px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(4px);
}

.word-item:hover {
  transform: scale(1.1);
  background: rgba(255, 255, 255, 1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.size-xl {
  font-size: 28px;
  font-weight: 700;
}

.size-lg {
  font-size: 22px;
  font-weight: 600;
}

.size-md {
  font-size: 18px;
  font-weight: 500;
}

.size-sm {
  font-size: 14px;
  font-weight: 400;
}

.word-count {
  font-size: 10px;
  color: #9CA3AF;
  margin-top: 4px;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #9CA3AF;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
  color: #D1D5DB;
}

.empty-state p {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #6B7280;
}

.empty-state span {
  font-size: 13px;
}

@media (max-width: 768px) {
  .wordcloud-container {
    padding: 16px;
    gap: 8px;
  }

  .word-item {
    padding: 6px 10px;
  }
}
</style>
