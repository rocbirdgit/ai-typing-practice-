<template>
  <div class="competition-lobby">
    <div class="lobby-header">
      <h1>打字竞赛</h1>
      <p>创建房间或加入好友的房间，与最多10人一起竞赛</p>
    </div>
    
    <div class="lobby-tabs">
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'create' }"
        @click="activeTab = 'create'"
      >
        创建房间
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'join' }"
        @click="activeTab = 'join'"
      >
        加入房间
      </button>
    </div>
    
    <div class="lobby-content">
      <div v-if="activeTab === 'create'" class="tab-panel">
        <div class="card">
          <h2>创建新房间</h2>
          <div class="form-group">
            <label>您的昵称</label>
            <input 
              v-model="nickname" 
              type="text" 
              placeholder="请输入您的昵称"
              maxlength="20"
              @keyup.enter="handleCreateRoom"
            />
          </div>
          <button 
            class="btn btn-primary create-btn"
            :disabled="!nickname.trim() || connecting"
            @click="handleCreateRoom"
          >
            {{ connecting ? '创建中...' : '创建房间' }}
          </button>
        </div>
        
        <div v-if="createdRoomId" class="room-created">
          <div class="success-icon">✓</div>
          <h3>房间创建成功!</h3>
          <div class="room-id-display">
            <span class="room-id-label">房间号</span>
            <span class="room-id">{{ createdRoomId }}</span>
          </div>
          <button class="copy-btn" @click="copyRoomId">复制房间号</button>
          <p class="tip">分享房间号给好友，等待他们加入后即可开始比赛</p>
        </div>
      </div>
      
      <div v-else class="tab-panel">
        <div class="card">
          <h2>加入房间</h2>
          <div class="form-group">
            <label>您的昵称</label>
            <input 
              v-model="nickname" 
              type="text" 
              placeholder="请输入您的昵称"
              maxlength="20"
              @keyup.enter="handleJoinRoom"
            />
          </div>
          <div class="form-group">
            <label>房间号</label>
            <input 
              v-model="roomIdToJoin" 
              type="text" 
              placeholder="请输入6位房间号"
              maxlength="6"
              @keyup.enter="handleJoinRoom"
            />
          </div>
          <button 
            class="btn btn-primary join-btn"
            :disabled="!nickname.trim() || !roomIdToJoin.trim() || connecting"
            @click="handleJoinRoom"
          >
            {{ connecting ? '加入中...' : '加入房间' }}
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="error" class="error-message">
      {{ error }}
    </div>
    
    <div class="features">
      <div class="feature-item">
        <div class="feature-icon">🎮</div>
        <h4>实时竞赛</h4>
        <p>与好友实时比拼打字速度和准确率</p>
      </div>
      <div class="feature-item">
        <div class="feature-icon">👥</div>
        <h4>最多10人</h4>
        <p>支持多人同时参与，热闹非凡</p>
      </div>
      <div class="feature-item">
        <div class="feature-icon">🏆</div>
        <h4>自动排名</h4>
        <p>比赛结束自动计算排名，公平公正</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useRaceWebSocket } from '@/composables/websocket/useRaceWebSocket'

const router = useRouter()
const { 
  connect, 
  createRoom, 
  joinRoom, 
  error, 
  roomId, 
  playerId, 
  isConnected 
} = useRaceWebSocket()

const activeTab = ref('create')
const nickname = ref('')
const roomIdToJoin = ref('')
const connecting = ref(false)
const createdRoomId = ref('')
const connectionTimeout = ref(null)

// 监听 roomId 变化，自动跳转到房间页面
watch(roomId, (newRoomId) => {
  if (newRoomId && playerId.value) {
    connecting.value = false
    createdRoomId.value = newRoomId
    
    // 清除超时定时器
    if (connectionTimeout.value) {
      clearTimeout(connectionTimeout.value)
      connectionTimeout.value = null
    }
    
    // 延迟跳转，让用户看到房间号
    setTimeout(() => {
      router.push(`/competition/${newRoomId}?playerId=${playerId.value}`)
    }, 3000)
  }
})

// 监听错误状态
watch(error, (newError) => {
  if (newError) {
    connecting.value = false
    if (connectionTimeout.value) {
      clearTimeout(connectionTimeout.value)
      connectionTimeout.value = null
    }
  }
})

// 监听连接状态
watch(isConnected, (connected) => {
  if (!connected && connecting.value) {
    // 连接断开，重置状态
    connecting.value = false
  }
})

/**
 * 创建房间处理函数
 */
const handleCreateRoom = async () => {
  if (!nickname.value.trim() || connecting.value) return
  
  connecting.value = true
  error.value = ''
  
  try {
    await connect()
    createRoom(nickname.value.trim())
    
    // 设置连接超时（5秒）
    connectionTimeout.value = setTimeout(() => {
      if (connecting.value && !roomId.value) {
        connecting.value = false
        error.value = '连接超时，请检查后端服务是否启动'
      }
    }, 5000)
  } catch (e) {
    console.error('WebSocket connection failed:', e)
    connecting.value = false
    error.value = '无法连接到服务器，请检查后端服务是否启动'
  }
}

/**
 * 加入房间处理函数
 */
const handleJoinRoom = async () => {
  if (!nickname.value.trim() || !roomIdToJoin.value.trim() || connecting.value) return
  
  connecting.value = true
  error.value = ''
  
  try {
    await connect()
    joinRoom(roomIdToJoin.value.trim(), nickname.value.trim())
    
    // 设置连接超时（5秒）
    connectionTimeout.value = setTimeout(() => {
      if (connecting.value && !roomId.value) {
        connecting.value = false
        error.value = '连接超时，请检查后端服务是否启动'
      }
    }, 5000)
  } catch (e) {
    console.error('WebSocket connection failed:', e)
    connecting.value = false
    error.value = '无法连接到服务器，请检查后端服务是否启动'
  }
}

/**
 * 复制房间号到剪贴板
 */
const copyRoomId = () => {
  if (createdRoomId.value) {
    navigator.clipboard.writeText(createdRoomId.value)
ElMessage.success('房间号已复制');
  }
}

onMounted(() => {
  // 检查 URL 参数
  const urlParams = new URLSearchParams(window.location.search)
  const urlRoomId = urlParams.get('roomId')
  
  if (urlRoomId) {
    roomIdToJoin.value = urlRoomId
    activeTab.value = 'join'
  }
})

onUnmounted(() => {
  // 清理超时定时器
  if (connectionTimeout.value) {
    clearTimeout(connectionTimeout.value)
  }
})
</script>

<style scoped>
.competition-lobby {
  max-width: 600px;
  margin: 0 auto;
  padding: 40px 20px;
}

.lobby-header {
  text-align: center;
  margin-bottom: 40px;
}

.lobby-header h1 {
  font-size: 36px;
  font-weight: 700;
  color: #111827;
  margin: 0 0 12px 0;
}

.lobby-header p {
  font-size: 16px;
  color: #6B7280;
  margin: 0;
}

.lobby-tabs {
  display: flex;
  background-color: #F3F4F6;
  border-radius: 12px;
  padding: 4px;
  margin-bottom: 24px;
}

.tab-btn {
  flex: 1;
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  background-color: transparent;
  color: #6B7280;
}

.tab-btn.active {
  background-color: white;
  color: #111827;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.tab-panel {
  min-height: 300px;
}

.card {
  background-color: white;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.card h2 {
  font-size: 20px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 24px 0;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 8px;
}

.form-group input {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.2s, box-shadow 0.2s;
  box-sizing: border-box;
}

.form-group input:focus {
  outline: none;
  border-color: #3B82F6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.form-group input::placeholder {
  color: #9CA3AF;
}

.btn {
  width: 100%;
  padding: 14px 24px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 15px;
  cursor: pointer;
  transition: all 0.2s;
  border: none;
}

.btn-primary {
  background: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.room-created {
  background-color: #ECFDF5;
  border-radius: 16px;
  padding: 32px;
  margin-top: 24px;
  text-align: center;
}

.success-icon {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background-color: #10B981;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  margin: 0 auto 16px;
}

.room-created h3 {
  font-size: 20px;
  font-weight: 600;
  color: #065F46;
  margin: 0 0 16px 0;
}

.room-id-display {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
}

.room-id-label {
  font-size: 12px;
  color: #059669;
  font-weight: 500;
}

.room-id {
  font-size: 48px;
  font-weight: 700;
  color: #065F46;
  letter-spacing: 8px;
}

.copy-btn {
  padding: 10px 32px;
  background-color: #10B981;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s;
}

.copy-btn:hover {
  opacity: 0.9;
}

.room-created .tip {
  font-size: 13px;
  color: #047857;
  margin: 16px 0 0 0;
}

.error-message {
  background-color: #FEF2F2;
  border: 1px solid #FECACA;
  border-radius: 8px;
  padding: 12px 16px;
  margin-top: 16px;
  color: #DC2626;
  font-size: 14px;
  text-align: center;
}

.features {
  display: flex;
  gap: 16px;
  margin-top: 40px;
}

.feature-item {
  flex: 1;
  background-color: white;
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.feature-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.feature-item h4 {
  font-size: 14px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 8px 0;
}

.feature-item p {
  font-size: 12px;
  color: #6B7280;
  margin: 0;
  line-height: 1.5;
}
</style>