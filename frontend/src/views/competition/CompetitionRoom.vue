<template>
  <div class="competition-room-page">
    <div class="room-header">
      <div class="room-info">
        <h2>竞赛房间</h2>
        <div class="room-id-row">
          <span class="room-id-label">房间号</span>
          <span class="room-id">{{ roomId }}</span>
          <button class="copy-btn" @click="copyRoomId">复制</button>
        </div>
        <div class="player-count">
          <span>{{ players.length }} / {{ maxPlayers }}</span>
        </div>
      </div>
      <button class="leave-btn" @click="handleLeave">离开房间</button>
    </div>
    
    <div class="main-content">
      <div class="players-section">
        <h3>参赛选手</h3>
        <div class="players-grid">
          <PlayerCard 
            v-for="player in players" 
            :key="player.player_id"
            :player="player"
            :is-me="player.player_id === playerId"
            :show-progress="roomState === 'PLAYING'"
          />
        </div>
        
        <div v-if="roomState === 'WAITING' || roomState === 'READY'" class="waiting-actions">
          <button 
            v-if="isHost && players.length >= 2"
            class="start-btn"
            @click="handleStartGame"
          >
            开始比赛
          </button>
          <p v-else-if="roomState === 'WAITING'">等待其他玩家加入...</p>
          <p v-else>等待房主开始比赛...</p>
        </div>
      </div>
      
      <div v-if="roomState === 'PLAYING'" class="game-section">
        <div class="my-stats">
          <div class="stat-item">
            <span class="stat-label">进度</span>
            <span class="stat-value">{{ myProgress.toFixed(1) }}%</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">速度</span>
            <span class="stat-value">{{ mySpeed }} WPM</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">时间</span>
            <span class="stat-value">{{ formatTime(elapsedTime) }}</span>
          </div>
        </div>
        
        <div class="text-display">
          <span 
            v-for="(char, index) in gameText" 
            :key="index"
            :class="getCharClass(index)"
          >{{ char }}</span>
        </div>
        
        <textarea
          ref="typingArea"
          v-model="typedText"
          @input="handleTyping"
          @keydown="handleKeyDown"
          :disabled="!canType"
          placeholder="等待比赛开始..."
          class="typing-input"
        ></textarea>
        
        <div class="typing-info">
          <span>正确: <span class="correct-count">{{ correctCount }}</span></span>
          <span>错误: <span class="error-count">{{ errorCount }}</span></span>
        </div>
      </div>
    </div>
    
    <CountdownOverlay 
      :show="showCountdown" 
      :countdown="countdown" 
    />
    
    <ResultModal 
      :show="showResults" 
      :results="results"
      @replay="handleReplay"
      @leave="handleLeave"
    />
    
    <div v-if="error" class="error-message">
      {{ error }}
    </div>
  </div>
</template>

<script setup>import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useRaceWebSocket } from '@/composables/websocket/useRaceWebSocket';
import PlayerCard from './components/PlayerCard.vue';
import CountdownOverlay from './components/CountdownOverlay.vue';
import ResultModal from '@/components/ResultModal.vue';
import { ElMessage } from 'element-plus';
const route = useRoute();
const router = useRouter();
const { players, roomState, gameText, countdown, results, winnerId, error, roomId, playerId, connect, enterRoom, startGame, updateProgress, playerFinish, leaveRoom, disconnect } = useRaceWebSocket();
const maxPlayers = 10;
const typedText = ref('');
const myProgress = ref(0);
const mySpeed = ref(0);
const correctCount = ref(0);
const errorCount = ref(0);
const elapsedTime = ref(0);
const canType = ref(false);
const showCountdown = ref(false);
const showResults = ref(false);
const typingArea = ref(null);
let timerInterval = null;
let progressInterval = null;
let startTime = null;
const isHost = computed(() => {
 const host = players.value.find(p => p.is_host);
 return host?.player_id === playerId.value;
});
const getCharClass = (index) => {
 if (index < typedText.value.length) {
 if (typedText.value[index] === gameText.value[index]) {
 return 'correct';
 }
 return 'error';
 }
 else if (index === typedText.value.length && canType.value) {
 return 'current';
 }
 return '';
};
const formatTime = (seconds) => {
 const mins = Math.floor(seconds / 60);
 const secs = Math.floor(seconds % 60);
 return `${mins}:${secs.toString().padStart(2, '0')}`;
};
const copyRoomId = () => {
 if (roomId.value) {
 navigator.clipboard.writeText(roomId.value);
 ElMessage.success('房间号已复制');
 }
};
const handleTyping = () => {
 if (!canType.value || !gameText.value)
 return;
 const target = gameText.value;
 const input = typedText.value;
 let correct = 0;
 let errors = 0;
 for (let i = 0; i < input.length; i++) {
 if (i < target.length && input[i] === target[i]) {
 correct++;
 }
 else {
 errors++;
 }
 }
 correctCount.value = correct;
 errorCount.value = errors;
 myProgress.value = (correct / target.length) * 100;
 const elapsed = (Date.now() - startTime) / 1000;
 if (elapsed > 0 && correct > 0) {
 mySpeed.value = Math.round((correct / 5) / (elapsed / 60));
 }
 if (correct >= target.length) {
 handleFinish();
 }
};
const handleKeyDown = (event) => {
 if (!canType.value)
 event.preventDefault();
};
const handleFinish = () => {
 if (!startTime)
 return;
 const totalTime = (Date.now() - startTime) / 1000;
 elapsedTime.value = totalTime;
 canType.value = false;
 playerFinish(typedText.value, totalTime);
};
const handleStartGame = () => {
 startGame();
};
const handleLeave = () => {
 leaveRoom();
 disconnect();
 router.push('/competition');
};
const handleReplay = () => {
 showResults.value = false;
 typedText.value = '';
 correctCount.value = 0;
 errorCount.value = 0;
 myProgress.value = 0;
 mySpeed.value = 0;
 elapsedTime.value = 0;
 canType.value = false;
 startGame();
};
const startTimer = () => {
 startTime = Date.now();
 timerInterval = setInterval(() => {
 if (canType.value) {
 elapsedTime.value = (Date.now() - startTime) / 1000;
 }
 }, 100);
};
const startProgressReporting = () => {
 progressInterval = setInterval(() => {
 if (canType.value && gameText.value) {
 updateProgress(myProgress.value, mySpeed.value);
 }
 }, 1000);
};
const stopTimers = () => {
 if (timerInterval) {
 clearInterval(timerInterval);
 timerInterval = null;
 }
 if (progressInterval) {
 clearInterval(progressInterval);
 progressInterval = null;
 }
};
watch(countdown, (newVal) => {
 if (newVal > 0) {
 showCountdown.value = true;
 canType.value = false;
 }
 else if (newVal === 0 && showCountdown.value) {
 showCountdown.value = false;
 canType.value = true;
 startTimer();
 startProgressReporting();
 nextTick(() => {
 typingArea.value?.focus();
 });
 }
});
watch(roomState, (newState) => {
 if (newState === 'FINISHED') {
 stopTimers();
 canType.value = false;
 setTimeout(() => {
 showResults.value = true;
 }, 500);
 }
});
onMounted(async () => {
 const urlParams = new URLSearchParams(window.location.search);
 const urlPlayerId = urlParams.get('playerId');
 const urlRoomId = route.params.id;
 try {
 await connect();
 if (urlPlayerId && urlRoomId) {
 enterRoom(urlRoomId, urlPlayerId);
 }
 }
 catch (e) {
 console.error('WebSocket connection failed:', e);
 }
});
onUnmounted(() => {
 stopTimers();
 disconnect();
});
</script>

<style scoped>
.competition-room-page {
  max-width: 900px;
  margin: 0 auto;
  padding: 24px;
}

.room-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.room-info h2 {
  font-size: 24px;
  font-weight: 700;
  color: #111827;
  margin: 0 0 12px 0;
}

.room-id-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.room-id-label {
  font-size: 14px;
  color: #6B7280;
}

.room-id {
  font-size: 28px;
  font-weight: 700;
  color: #3B82F6;
  letter-spacing: 4px;
}

.copy-btn {
  padding: 6px 12px;
  background-color: #F3F4F6;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  color: #374151;
  transition: background-color 0.2s;
}

.copy-btn:hover {
  background-color: #E5E7EB;
}

.player-count {
  font-size: 14px;
  color: #6B7280;
  margin-top: 8px;
}

.player-count span {
  font-weight: 600;
  color: #3B82F6;
}

.leave-btn {
  padding: 10px 20px;
  background-color: #FEF2F2;
  border: 1px solid #FECACA;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  color: #DC2626;
  cursor: pointer;
  transition: all 0.2s;
}

.leave-btn:hover {
  background-color: #FEE2E2;
}

.main-content {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 24px;
}

.players-section {
  background-color: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.players-section h3 {
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 16px 0;
}

.players-grid {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-height: 400px;
  overflow-y: auto;
}

.waiting-actions {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #E5E7EB;
  text-align: center;
}

.start-btn {
  padding: 14px 48px;
  background: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.start-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.waiting-actions p {
  font-size: 14px;
  color: #6B7280;
  margin: 0;
}

.game-section {
  background-color: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.my-stats {
  display: flex;
  gap: 24px;
  margin-bottom: 20px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-label {
  font-size: 12px;
  color: #6B7280;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  color: #111827;
}

.text-display {
  font-size: 20px;
  line-height: 2;
  padding: 20px;
  background-color: #F9FAFB;
  border-radius: 12px;
  margin-bottom: 20px;
  font-family: 'Consolas', 'Monaco', monospace;
  min-height: 120px;
}

.text-display .correct {
  color: #10B981;
}

.text-display .error {
  color: #EF4444;
  background-color: #FEE2E2;
}

.text-display .current {
  background-color: #FEF3C7;
}

.typing-input {
  width: 100%;
  height: 120px;
  padding: 16px;
  font-size: 16px;
  font-family: 'Consolas', 'Monaco', monospace;
  border: 2px solid #E5E7EB;
  border-radius: 12px;
  resize: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  box-sizing: border-box;
}

.typing-input:focus {
  outline: none;
  border-color: #3B82F6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.typing-input:disabled {
  background-color: #F3F4F6;
  cursor: not-allowed;
}

.typing-info {
  display: flex;
  gap: 24px;
  margin-top: 12px;
  font-size: 14px;
  color: #6B7280;
}

.correct-count {
  color: #10B981;
  font-weight: 600;
}

.error-count {
  color: #EF4444;
  font-weight: 600;
}

.error-message {
  background-color: #FEF2F2;
  border: 1px solid #FECACA;
  border-radius: 8px;
  padding: 12px 16px;
  margin-top: 16px;
  color: #DC2626;
  font-size: 14px;
}

@media (max-width: 768px) {
  .main-content {
    grid-template-columns: 1fr;
  }
  
  .room-header {
    flex-direction: column;
    gap: 16px;
  }
}
</style>