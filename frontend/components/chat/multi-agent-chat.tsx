"use client"

import { useState, useRef, useEffect } from "react"
import { useStore } from "@/stores/use-store"
import { api } from "@/lib/api"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { formatDate, formatDuration } from "@/lib/utils"
import { Send, Bot, User, Loader2, Brain, Wrench } from "lucide-react"
import { toast } from "sonner"

export function MultiAgentChat() {
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const [selectedAgent, setSelectedAgent] = useState<string | null>(null)
  const { messages, addMessage, appendToLastMessage, currentSessionId, setCurrentSessionId, agents } = useStore()
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages])

  async function handleSend() {
    if (!input.trim() || loading) return
    const msg = input.trim()
    setInput("")

    try {
      let sessionId = currentSessionId
      if (!sessionId) {
        const session = await api.createSession({ title: msg.slice(0, 100) })
        sessionId = session.id
        setCurrentSessionId(sessionId)
      }

      addMessage({
        id: Date.now().toString(),
        content: msg,
        role: "user",
        session_id: sessionId,
        created_at: new Date().toISOString(),
      })

      setLoading(true)

      if (selectedAgent) {
        const result = await api.executeAgent(selectedAgent, { task: msg, session_id: sessionId })
        addMessage({
          id: (Date.now() + 1).toString(),
          content: result.content || "No response",
          role: "assistant",
          agent_id: selectedAgent,
          session_id: sessionId,
          reasoning: result.reasoning,
          tokens_used: result.tokens_used,
          latency_ms: result.latency_ms,
          model_used: result.model_used,
          created_at: new Date().toISOString(),
        })
      } else {
        const result = await api.sendMessage(sessionId, { content: msg })
        addMessage({
          id: (Date.now() + 1).toString(),
          content: "Multi-agent processing complete",
          role: "assistant",
          session_id: sessionId,
          created_at: new Date().toISOString(),
        })
      }
    } catch (err: any) {
      toast.error(err.message || "Failed to send message")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex h-full gap-4">
      <div className="flex w-48 flex-col gap-2 rounded-lg border p-2">
        <p className="px-2 text-xs font-medium text-muted-foreground">Select Agent</p>
        <button
          onClick={() => setSelectedAgent(null)}
          className={`rounded-md px-2 py-1.5 text-left text-xs ${!selectedAgent ? "bg-accent" : "hover:bg-accent"}`}
        >
          Auto (All Agents)
        </button>
        {agents.map((agent) => (
          <button
            key={agent.id}
            onClick={() => setSelectedAgent(agent.id)}
            className={`rounded-md px-2 py-1.5 text-left text-xs ${selectedAgent === agent.id ? "bg-accent" : "hover:bg-accent"}`}
          >
            <div className="flex items-center gap-2">
              <Bot className="h-3 w-3" />
              <span>{agent.name}</span>
            </div>
          </button>
        ))}
      </div>

      <div className="flex flex-1 flex-col rounded-lg border">
        <ScrollArea ref={scrollRef} className="flex-1 p-4">
          <div className="space-y-4">
            {messages.map((msg) => (
              <div key={msg.id} className={`flex gap-3 ${msg.role === "user" ? "justify-end" : ""}`}>
                <div className={`max-w-[80%] rounded-lg p-3 ${msg.role === "user" ? "bg-primary text-primary-foreground" : "bg-muted"}`}>
                  <div className="mb-1 flex items-center gap-2">
                    {msg.role === "user" ? (
                      <User className="h-3 w-3" />
                    ) : (
                      <Bot className="h-3 w-3" />
                    )}
                    <span className="text-xs font-medium">{msg.role}</span>
                    {msg.agent_id && <Badge variant="outline" className="text-[10px]">{msg.agent_id.slice(0, 8)}</Badge>}
                    {msg.model_used && <span className="text-[10px] text-muted-foreground">{msg.model_used}</span>}
                    {msg.latency_ms && <span className="text-[10px] text-muted-foreground">{formatDuration(msg.latency_ms)}</span>}
                  </div>
                  <p className="whitespace-pre-wrap text-sm">{msg.content}</p>
                  {msg.reasoning && (
                    <details className="mt-2">
                      <summary className="flex cursor-pointer items-center gap-1 text-xs text-muted-foreground">
                        <Brain className="h-3 w-3" /> Reasoning
                      </summary>
                      <p className="mt-1 text-xs text-muted-foreground">{msg.reasoning}</p>
                    </details>
                  )}
                  {msg.tokens_used && (
                    <p className="mt-1 text-[10px] text-muted-foreground">{msg.tokens_used} tokens used</p>
                  )}
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Loader2 className="h-4 w-4 animate-spin" />
                Processing...
              </div>
            )}
          </div>
        </ScrollArea>

        <div className="border-t p-3">
          <div className="flex gap-2">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && handleSend()}
              placeholder={selectedAgent ? "Send task to agent..." : "Ask all agents..."}
              className="flex-1 rounded-md border bg-background px-3 py-2 text-sm"
            />
            <Button onClick={handleSend} disabled={loading || !input.trim()} size="icon">
              <Send className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}
