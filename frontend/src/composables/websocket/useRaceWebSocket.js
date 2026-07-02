import { ref, onUnmounted } from 'vue'

export function useRaceWebSocket() {
  const ws = ref(null)
  const players = ref([])
  const roomState = ref('WAITING')
  const gameText = ref('')
  const countdown = ref(0)
  const gameStarted = ref(false)
  const results = ref([])
  const winnerId = ref(null)
  const error = ref('')
  const roomId = ref('')
  const playerId = ref('')
  const isConnected = ref(false)
  const reconnectAttempts = ref(0)
  const maxReconnectAttempts = 3
  
  let pingInterval = null
  let clientId = Math.random().toString(36).substr(2, 9)
  
  const getWsUrl = () => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    return `${protocol}//${window.location.host}/ws/race/${clientId}`
  }
  
  const connect = () => {
    return new Promise((resolve, reject) => {
      if (ws.value) {
        ws.value.close()
      }
      
      ws.value = new WebSocket(getWsUrl())
      
      ws.value.onopen = () => {
        isConnected.value = true
        reconnectAttempts.value = 0
        startPing()
        resolve()
      }
      
      ws.value.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data)
          handleMessage(message)
        } catch (e) {
          console.error('WebSocket message parse error:', e)
        }
      }
      
      ws.value.onclose = (event) => {
        isConnected.value = false
        stopPing()
        
        if (playerId.value && event.code !== 1000 && reconnectAttempts.value < maxReconnectAttempts) {
          reconnectAttempts.value++
          setTimeout(() => {
            connect()
          }, 2000)
        }
      }
      
      ws.value.onerror = () => {
        isConnected.value = false
        reject(new Error('WebSocket connection error'))
      }
    })
  }
  
  const startPing = () => {
    stopPing()
    pingInterval = setInterval(() => {
      if (ws.value && ws.value.readyState === WebSocket.OPEN) {
        sendMessage('ping', {})
      }
    }, 30000)
  }
  
  const stopPing = () => {
    if (pingInterval) {
      clearInterval(pingInterval)
      pingInterval = null
    }
  }
  
  const sendMessage = (event, data = {}) => {
    if (!ws.value || ws.value.readyState !== WebSocket.OPEN) {
      console.warn('WebSocket not connected')
      return
    }
    
    const message = JSON.stringify({ event, data })
    ws.value.send(message)
  }
  
  const handleMessage = (message) => {
    const { event, data } = message
    
    switch (event) {
      case 'room_created':
        roomId.value = data.room_id
        playerId.value = data.player_id
        players.value = data.players
        roomState.value = data.state
        error.value = ''
        break
        
      case 'room_joined':
        roomId.value = data.room_id
        playerId.value = data.player_id
        players.value = data.players
        roomState.value = data.state
        error.value = ''
        break
        
      case 'reconnected':
        roomId.value = data.room_id
        playerId.value = data.player_id
        players.value = data.players
        roomState.value = data.state
        gameText.value = data.text || ''
        error.value = ''
        break
        
      case 'player_left':
        players.value = data.players
        break
        
      case 'game_started':
        gameText.value = data.text
        countdown.value = data.countdown
        roomState.value = 'PLAYING'
        gameStarted.value = false
        break
        
      case 'progress_update':
        const idx = players.value.findIndex(p => p.player_id === data.player_id)
        if (idx !== -1) {
          players.value[idx].progress = data.progress
          players.value[idx].speed = data.speed
        }
        break
        
      case 'player_finished':
        const finishedIdx = players.value.findIndex(p => p.player_id === data.player_id)
        if (finishedIdx !== -1) {
          players.value[finishedIdx].finished = true
        }
        break
        
      case 'game_over':
        results.value = data.results
        winnerId.value = data.winner_id
        roomState.value = 'FINISHED'
        gameStarted.value = false
        break
        
      case 'error':
        error.value = data.message
        break
        
      case 'pong':
        break
        
      default:
        console.warn('Unknown event:', event)
    }
  }
  
  const createRoom = (nickname) => {
    sendMessage('create_room', { nickname })
  }
  
  const joinRoom = (room_id, nickname) => {
    sendMessage('join_room', { room_id, nickname })
  }
  
  const enterRoom = (room_id, player_id) => {
    sendMessage('enter_room', { room_id, player_id })
  }
  
  const reconnect = (player_id) => {
    sendMessage('reconnect', { player_id })
  }
  
  const startGame = () => {
    sendMessage('start_game', {})
  }
  
  const updateProgress = (progress, speed) => {
    sendMessage('typing_progress', { progress, speed })
  }
  
  const playerFinish = (finalText, totalTime) => {
    sendMessage('player_finish', { final_text: finalText, total_time: totalTime })
  }
  
  const leaveRoom = () => {
    sendMessage('leave_room', {})
    playerId.value = ''
    roomId.value = ''
  }
  
  const disconnect = () => {
    stopPing()
    if (ws.value) {
      ws.value.close()
      ws.value = null
    }
    isConnected.value = false
  }
  
  onUnmounted(() => {
    disconnect()
  })
  
  return {
    ws,
    players,
    roomState,
    gameText,
    countdown,
    gameStarted,
    results,
    winnerId,
    error,
    roomId,
    playerId,
    isConnected,
    connect,
    createRoom,
    joinRoom,
    enterRoom,
    reconnect,
    startGame,
    updateProgress,
    playerFinish,
    leaveRoom,
    disconnect
  }
}