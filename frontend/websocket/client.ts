const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000"

type MessageHandler = (data: any) => void

class WebSocketClient {
  private ws: WebSocket | null = null
  private handlers: Map<string, Set<MessageHandler>> = new Map()
  private reconnectTimer: any = null
  private channel: string = "global"

  connect(channel: string = "global", token?: string) {
    this.channel = channel
    const url = `${WS_URL}/ws/${channel}${token ? `?token=${token}` : ""}`
    this.ws = new WebSocket(url)
    this.ws.onopen = () => console.log("[WS] Connected:", channel)
    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        const type = data.type
        if (type && this.handlers.has(type)) this.handlers.get(type)!.forEach((h) => h(data))
        if (this.handlers.has("*")) this.handlers.get("*")!.forEach((h) => h(data))
      } catch (e) { console.error("[WS] Parse error:", e) }
    }
    this.ws.onclose = () => {
      console.log("[WS] Disconnected")
      this.reconnectTimer = setTimeout(() => this.connect(channel, token), 3000)
    }
    this.ws.onerror = (err) => console.error("[WS] Error:", err)
  }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer)
    if (this.ws) { this.ws.close(); this.ws = null }
  }

  on(type: string, handler: MessageHandler) {
    if (!this.handlers.has(type)) this.handlers.set(type, new Set())
    this.handlers.get(type)!.add(handler)
    return () => this.handlers.get(type)?.delete(handler)
  }

  send(data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) this.ws.send(JSON.stringify(data))
  }
}

export const wsClient = new WebSocketClient()
