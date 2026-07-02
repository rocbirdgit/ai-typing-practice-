<template>
  <div class="radar-section">
    <div class="section-header">
      <h3 class="section-title">
        <el-icon><DataLine /></el-icon>
        五维能力分析
      </h3>
    </div>

    <div class="radar-container">
      <div class="radar-chart" ref="chartRef"></div>
      <div class="radar-legend">
        <div
          v-for="(item, index) in legendItems"
          :key="index"
          class="legend-item"
        >
          <span class="legend-dot" :style="{ background: colors[index] }"></span>
          <span class="legend-label">{{ item.label }}</span>
          <span class="legend-value">{{ item.value }}%</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick, computed } from 'vue'
import * as echarts from 'echarts'
import { DataLine } from '@element-plus/icons-vue'

const props = defineProps({
  radar: {
    type: Object,
    default: () => ({
      speed: 0,
      accuracy: 0,
      stability: 0,
      technique: 0,
      endurance: 0
    })
  }
})

const chartRef = ref(null)
let chart = null

const colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6']

const legendItems = computed(() => [
  { label: '速度', value: props.radar.speed || 0 },
  { label: '准确率', value: props.radar.accuracy || 0 },
  { label: '稳定性', value: props.radar.stability || 0 },
  { label: '指法', value: props.radar.technique || 0 },
  { label: '耐力', value: props.radar.endurance || 0 }
])

/**
 * 初始化雷达图
 */
const initChart = () => {
  if (!chartRef.value) return

  nextTick(() => {
    if (chart) {
      chart.dispose()
    }

    chart = echarts.init(chartRef.value)

    const option = {
      radar: {
        indicator: [
          { name: '速度', max: 100 },
          { name: '准确率', max: 100 },
          { name: '稳定性', max: 100 },
          { name: '指法', max: 100 },
          { name: '耐力', max: 100 }
        ],
        radius: '65%',
        splitNumber: 4,
        axisName: {
          color: '#6B7280',
          fontSize: 12
        },
        splitLine: {
          lineStyle: {
            color: '#E5E7EB'
          }
        },
        splitArea: {
          show: true,
          areaStyle: {
            color: ['#F9FAFB', '#F3F4F6', '#E5E7EB', '#D1D5DB']
          }
        },
        axisLine: {
          lineStyle: {
            color: '#D1D5DB'
          }
        }
      },
      series: [
        {
          type: 'radar',
          data: [
            {
              value: [
                props.radar.speed || 0,
                props.radar.accuracy || 0,
                props.radar.stability || 0,
                props.radar.technique || 0,
                props.radar.endurance || 0
              ],
              name: '能力值',
              lineStyle: {
                color: '#3B82F6',
                width: 2
              },
              areaStyle: {
                color: new echarts.graphic.RadialGradient(0.5, 0.5, 1, [
                  { offset: 0, color: 'rgba(59, 130, 246, 0.4)' },
                  { offset: 1, color: 'rgba(59, 130, 246, 0.1)' }
                ])
              },
              itemStyle: {
                color: '#3B82F6'
              },
              symbol: 'circle',
              symbolSize: 6
            }
          ]
        }
      ]
    }

    chart.setOption(option)
  })
}

onMounted(() => {
  initChart()
})

watch(() => props.radar, () => {
  initChart()
}, { deep: true })
</script>

<style scoped>
.radar-section {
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

.radar-container {
  display: flex;
  gap: 32px;
  align-items: center;
}

.radar-chart {
  flex: 1;
  height: 280px;
}

.radar-legend {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 140px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-label {
  flex: 1;
  font-size: 13px;
  color: #6B7280;
}

.legend-value {
  font-size: 14px;
  font-weight: 600;
  color: #111827;
}

@media (max-width: 768px) {
  .radar-container {
    flex-direction: column;
  }

  .radar-chart {
    width: 100%;
    height: 240px;
  }

  .radar-legend {
    flex-direction: row;
    flex-wrap: wrap;
    min-width: auto;
  }

  .legend-item {
    min-width: 100px;
  }
}
</style>
