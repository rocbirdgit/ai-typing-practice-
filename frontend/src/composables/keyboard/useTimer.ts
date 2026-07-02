import { ref, onUnmounted } from 'vue';
import { TYPING_CONFIG } from '@/utils/typing';

export function useTimer() {
  const elapsedTime = ref(0);
  const startTime = ref<number | null>(null);
  const isRunning = ref(false);
  let timer: ReturnType<typeof setInterval> | null = null;

  const start = () => {
    if (timer) return;
    if (!startTime.value) {
      startTime.value = Date.now();
    }
    isRunning.value = true;
    
    timer = setInterval(() => {
      if (isRunning.value && startTime.value) {
        elapsedTime.value = Math.floor((Date.now() - startTime.value) / 1000);
      }
    }, TYPING_CONFIG.TIMER_INTERVAL);
  };

  const stop = () => {
    isRunning.value = false;
  };

  const pause = () => {
    isRunning.value = false;
  };

  const resume = () => {
    if (!startTime.value) {
      startTime.value = Date.now();
    }
    isRunning.value = true;
  };

  const reset = () => {
    if (timer) {
      clearInterval(timer);
      timer = null;
    }
    elapsedTime.value = 0;
    startTime.value = null;
    isRunning.value = false;
  };

  const destroy = () => {
    if (timer) {
      clearInterval(timer);
      timer = null;
    }
  };

  onUnmounted(() => {
    destroy();
  });

  return {
    elapsedTime,
    startTime,
    isRunning,
    start,
    stop,
    pause,
    resume,
    reset,
    destroy,
  };
}