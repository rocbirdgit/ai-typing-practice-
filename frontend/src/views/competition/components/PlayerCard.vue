<template>
  <div class="player-card" :class="{ 'is-finished': player.finished, 'is-me': isMe, 'is-host': player.is_host }">
    <div class="player-avatar">
      <span>{{ player.nickname.charAt(0) }}</span>
      <span v-if="player.is_host" class="host-badge">房主</span>
      <span v-if="isMe" class="me-badge">我</span>
    </div>
    <div class="player-info">
      <div class="player-name">
        {{ player.nickname }}
        <span v-if="player.finished" class="finished-tag">✓ 已完成</span>
      </div>
      <div v-if="showProgress && !player.finished" class="progress-section">
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: player.progress + '%' }"></div>
        </div>
        <div class="progress-stats">
          <span class="progress-percent">{{ player.progress.toFixed(1) }}%</span>
          <span class="speed">⚡ {{ player.speed }} WPM</span>
        </div>
      </div>
      <div v-else-if="player.finished" class="finished-stats">
        <span class="finish-time">⏱ {{ formatTime(player.finish_time) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  player: {
    type: Object,
    required: true
  },
  isMe: {
    type: Boolean,
    default: false
  },
  showProgress: {
    type: Boolean,
    default: false
  }
})

const formatTime = (seconds) => {
  if (!seconds) return '--'
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}
</script>

<style scoped>
.player-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background-color: #FFFFFF;
  border-radius: 12px;
  border: 1px solid #E5E7EB;
  transition: all 0.2s ease;
  position: relative;
}

.player-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border-color: #D1D5DB;
}

.player-card.is-me {
  border-color: #3B82F6;
  background-color: #EFF6FF;
}

.player-card.is-finished {
  border-color: #10B981;
  background-color: #ECFDF5;
}

.player-card.is-host {
  border-left: 3px solid #F59E0B;
}

.player-avatar {
  position: relative;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 14px;
  flex-shrink: 0;
}

.host-badge {
  position: absolute;
  bottom: -4px;
  right: -4px;
  font-size: 8px;
  padding: 1px 4px;
  background-color: #F59E0B;
  color: white;
  border-radius: 4px;
  font-weight: 500;
}

.me-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  font-size: 8px;
  padding: 1px 4px;
  background-color: #3B82F6;
  color: white;
  border-radius: 4px;
  font-weight: 500;
}

.player-info {
  flex: 1;
  min-width: 0;
}

.player-name {
  font-weight: 600;
  color: #111827;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.finished-tag {
  font-size: 11px;
  padding: 2px 6px;
  background-color: #10B981;
  color: white;
  border-radius: 4px;
  font-weight: 500;
}

.progress-section {
  margin-top: 8px;
}

.progress-bar {
  height: 6px;
  background-color: #E5E7EB;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #10B981 0%, #3B82F6 50%, #F59E0B 100%);
  border-radius: 3px;
  transition: width 0.3s ease;
}

.progress-stats {
  display: flex;
  justify-content: space-between;
  margin-top: 4px;
  font-size: 12px;
  color: #6B7280;
}

.progress-percent {
  font-weight: 500;
}

.speed {
  font-weight: 500;
}

.finished-stats {
  margin-top: 8px;
  font-size: 12px;
  color: #6B7280;
}

.finish-time {
  font-weight: 500;
}
</style>