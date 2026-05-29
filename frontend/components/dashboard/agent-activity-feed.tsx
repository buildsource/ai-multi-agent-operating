"use client"

import { useEffect } from "react"
import { useStore } from "@/stores/use-store"
import { wsClient } from "@/websocket/client"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { formatDate } from "@/lib/utils"

export function AgentActivityFeed() {
  const messages = useStore((s) => s.messages)

  useEffect(() => {
    const unsub = wsClient.on("agent_status", (data) => {
      console.log("Agent status:", data)
    })
    return () => unsub()
  }, [])

  return (
    <Card className="h-full">
      <CardHeader>
        <CardTitle className="text-sm">Agent Activity Feed</CardTitle>
      </CardHeader>
      <CardContent>
        <ScrollArea className="h-[400px]">
          <div className="space-y-2">
            {messages.slice(-20).reverse().map((msg) => (
              <div key={msg.id} className="flex items-start gap-2 rounded-lg border p-2 text-xs">
                <Badge variant={msg.role === "user" ? "secondary" : "default"}>
                  {msg.role}
                </Badge>
                <div className="flex-1 truncate">
                  <p className="truncate">{msg.content}</p>
                  <p className="text-muted-foreground">{formatDate(msg.created_at)}</p>
                </div>
                {msg.tokens_used && (
                  <span className="text-muted-foreground">{msg.tokens_used} tokens</span>
                )}
              </div>
            ))}
            {messages.length === 0 && (
              <p className="py-8 text-center text-sm text-muted-foreground">No activity yet</p>
            )}
          </div>
        </ScrollArea>
      </CardContent>
    </Card>
  )
}
