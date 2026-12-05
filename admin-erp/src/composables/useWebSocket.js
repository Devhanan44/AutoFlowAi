import { onScopeDispose, ref } from 'vue'

const DEFAULT_RECONNECT_MS = 1000
const MAX_RECONNECT_MS = 15000
const HEARTBEAT_MS = 20000

export function useWebSocket(url = import.meta.env.VITE_WS_URL) {
  const isConnected = ref(false)
  const lastMessage = ref(null)
  const error = ref('')
  let socket = null
  let reconnectTimer = null
  let heartbeatTimer = null
  let reconnectDelay = DEFAULT_RECONNECT_MS
  let shouldReconnect = true

  function clearTimers() {
    window.clearTimeout(reconnectTimer)
    window.clearInterval(heartbeatTimer)
    reconnectTimer = null
    heartbeatTimer = null
  }

  function scheduleReconnect() {
    if (!shouldReconnect || reconnectTimer) return
    reconnectTimer = window.setTimeout(() => {
      reconnectTimer = null
      connect()
    }, reconnectDelay)
    reconnectDelay = Math.min(reconnectDelay * 2, MAX_RECONNECT_MS)
  }

  function connect() {
    if (!url || socket?.readyState === WebSocket.CONNECTING || socket?.readyState === WebSocket.OPEN) {
      return
    }
    shouldReconnect = true
    clearTimers()
    socket = new WebSocket(url)
    socket.addEventListener('open', () => {
      isConnected.value = true
      error.value = ''
      reconnectDelay = DEFAULT_RECONNECT_MS
      heartbeatTimer = window.setInterval(() => {
        sendJson({ type: 'ping', sent_at: new Date().toISOString() })
      }, HEARTBEAT_MS)
    })
    socket.addEventListener('message', (event) => {
      try {
        lastMessage.value = JSON.parse(event.data)
      } catch {
        error.value = 'Received a message that was not valid JSON'
      }
    })
    socket.addEventListener('error', () => {
      error.value = 'WebSocket connection error'
    })
    socket.addEventListener('close', () => {
      isConnected.value = false
      clearTimers()
      scheduleReconnect()
    })
  }

  function sendJson(message) {
    if (socket?.readyState !== WebSocket.OPEN) return false
    socket.send(JSON.stringify(message))
    return true
  }

  function disconnect() {
    shouldReconnect = false
    clearTimers()
    socket?.close()
    socket = null
    isConnected.value = false
  }

  onScopeDispose(disconnect)
  return { isConnected, lastMessage, error, connect, disconnect, sendJson }
}
