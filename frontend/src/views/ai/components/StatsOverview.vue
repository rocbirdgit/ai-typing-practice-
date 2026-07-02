<template>
  <div class="stats-overview">
    <!-- 等级卡片 -->
    <div class="level-card">
      <div class="level-badge" :class="`level-${level}`">
        <span class="level-number">{{ level }}</span>
      </div>
      <div class="level-info">
        <span class="level-name">{{ levelName }}</span>
        <span class="level-label">当前等级</span>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stat-card">
      <div class="stat-icon">
        <el-icon><Timer /></el-icon>
      </div>
      <div class="stat-content">
        <span class="stat-value">{{ formatDuration(totalDuration) }}</span>
        <span class="stat-label">累计练习时长</span>
      </div>
    </div>

    <div class="stat-card">
      <div class="stat-icon speed">
        <el-icon><Odometer /></el-icon>
      </div>
      <div class="stat-content">
        <span class="stat-value">{{ avgWpm }} <small>WPM</small></span>
        <span class="stat-label">平均打字速度</span>
      </div>
    </div>

    <div class="stat-card">
      <div class="stat-icon accuracy">
        <el-icon><Aim /></el-icon>
      </div>
      <div class="stat-content">
        <span class="stat-value">{{ avgAccuracy }}<small>%</small></span>
        <span class="stat-label">平均准确率</span>
      </div>
    </div>

    <div class="stat-card">
      <div class="stat-icon practice">
        <el-icon><Collection /></el-icon>
      </div>
      <div class="stat-content">
        <span class="stat-value">{{ totalPractices }}</span>
        <span class="stat-label">练习总次数</span>
      </div>
    </div>

    <!-- 趋势图 -->
    <div class="trend-card" v-if="latestTrend && latestTrend.length > 0">
      <div class="trend-header">
        <span class="trend-title">近期 WPM 趋势</span>
      </div>
      <div class="trend-chart" ref="chartRef"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { Timer, Odometer, Aim, Collection } from '@element-plus/icons-vue'

const props = defineProps({
  level: {
    type: Number,
    default: 1
  },
  levelName: {
    type: String,
    default: '入门'
  },
  totalDuration: {
    type: Number,
    default: 0
  },
  avgWpm: {
    type: Number,
    default: 0
  },
  avgAccuracy: {
    type: Number,
    default: 0
  },
  totalPractices: {
    type: Number,
    default: 0
  },
  latestTrend: {
    type: Array,
    default: () => []
  }
})

const chartRef = ref(null)
let chart = null

/**
 * 格式化时长
 */
const formatDuration = (minutes) => {
  if (minutes < 60) {
    return `${minutes}分钟`
  }
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  return `${hours}小时${mins > 0 ? mins + '分钟' : ''}`
}

/**
 * 初始化图表
 */
const initChart = () => {
  if (!chartRef.value || !props.latestTrend || props.latestTrend.length === 0) return

  nextTick(() => {
    if (chart) {
      chart.dispose()
    }

    chart = echarts.init(chartRef.value)

    const option = {
      grid: {
        left: 40,
        right: 20,
        top: 20,
        bottom: 30
      },
      xAxis: {
        type: 'category',
        data: props.latestTrend.map((_, i) => `#${i + 1}`),
        axisLine: { show: false },
        axisTick: { show: false },
        axisLabel: {
          color: '#9CA3AF',
          fontSize: 11
        }
      },
      yAxis: {
        type: 'value',
        splitLine: {
          lineStyle: {
            color: '#F3F4F6'
          }
        },
        axisLine: { show: false },
        axisTick: { show: false },
        axisLabel: {
          color: '#9CA3AF',
          fontSize: 11
        }
      },
      series: [
        {
          type: 'line',
          data: props.latestTrend,
          smooth: true,
          symbol: 'circle',
          symbolSize: 8,
          lineStyle: {
            color: '#3B82F6',
            width: 3
          },
          itemStyle: {
            color: '#3B82F6',
            borderWidth: 2,
            borderColor: '#FFFFFF'
          },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(59, 130, 246, 0.3)' },
              { offset: 1, color: 'rgba(59, 130, 246, 0.05)' }
            ])
          }
        }
      ]
    }

    chart.setOption(option)
  })
}

onMounted(() => {
  initChart()
})

watch(() => props.latestTrend, () => {
  initChart()
}, { deep: true })
</script>

<style scoped>
.stats-overview {
  display: grid;
  grid-template-columns: 200px 1fr;
  grid-template-rows: auto auto;
  gap: 16px;
  margin-bottom: 24px;
}

/* 等级卡片 */
.level-card {
  grid-row: span 2;
  background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  color: #FFFFFF;
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.3);
}

.level-badge {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(8px);
}

.level-number {
  font-size: 36px;
  font-weight: 700;
}

.level-info {
  text-align: center;
}

.level-name {
  display: block;
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 4px;
}

.level-label {
  font-size: 12px;
  opacity: 0.8;
}

/* 统计卡片 */
.stat-card {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: #EFF6FF;
  color: #3B82F6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.stat-icon.speed {
  background: #FEF3C7;
  color: #F59E0B;
}

.stat-icon.accuracy {
  background: #D1FAE5;
  color: #10B981;
}

.stat-icon.practice {
  background: #EDE9FE;
  color: #8B5CF6;
}

.stat-content {
  flex: 1;
}

.stat-value {
  display: block;
  font-size: 24px;
  font-weight: 700;
  color: #111827;
  line-height: 1.2;
}

.stat-value small {
  font-size: 14px;
  font-weight: 500;
  color: #6B7280;
}

.stat-label {
  font-size: 13px;
  color: #9CA3AF;
}

/* 趋势图 */
.trend-card {
  grid-column: 2;
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.trend-header {
  margin-bottom: 12px;
}

.trend-title {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
}

.trend-chart {
  height: 120px;
}

/* 响应式 */
@media (max-width: 768px) {
  .stats-overview {
    grid-template-columns: 1fr;
    grid-template-rows: auto;
  }

  .level-card {
    grid-row: auto;
    flex-direction: row;
    justify-content: flex-start;
    gap: 20px;
  }

  .level-badge {
    width: 60px;
    height: 60px;
  }

  .level-number {
    font-size: 28px;
  }

  .trend-card {
    grid-column: 1;
  }
}
</style>
