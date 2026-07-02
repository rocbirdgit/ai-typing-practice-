<template>
  <div v-if="show" class="countdown-overlay">
    <div class="countdown-content">
      <div class="countdown-number" :class="{ 'go': countdown === 0 }">
        {{ countdown === 0 ? 'GO!' : countdown }}
      </div>
      <div class="countdown-text">{{ countdown === 0 ? '开始打字!' : '准备开始...' }}</div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  show: {
    type: Boolean,
    default: false
  },
  countdown: {
    type: Number,
    default: 3
  }
})
</script>

<style scoped>
.countdown-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}

.countdown-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24px;
}

.countdown-number {
  font-size: 120px;
  font-weight: 800;
  color: #FFFFFF;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  animation: countDown 1s ease-out;
}

.countdown-number.go {
  animation: goAnimation 0.5s ease-out;
  color: #10B981;
}

@keyframes countDown {
  0% {
    transform: scale(1.5);
    opacity: 0;
  }
  50% {
    transform: scale(1.1);
    opacity: 1;
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

@keyframes goAnimation {
  0% {
    transform: scale(0.5);
    opacity: 0;
  }
  50% {
    transform: scale(1.2);
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

.countdown-text {
  font-size: 24px;
  font-weight: 600;
  color: #FFFFFF;
  letter-spacing: 2px;
}
</style>