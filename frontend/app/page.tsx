"use client"

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { MultiAgentChat } from "@/components/chat/multi-agent-chat"
import { WorkflowVisualizer } from "@/components/workflow/workflow-visualizer"
import { AnalyticsPanel } from "@/components/analytics/analytics-panel"
import { AgentActivityFeed } from "@/components/dashboard/agent-activity-feed"
import { Sidebar } from "@/components/dashboard/sidebar"

export default function Home() {
  return (
    <div className="flex h-screen overflow-hidden bg-background">
      <Sidebar />
      <main className="flex flex-1 flex-col overflow-hidden">
        <header className="flex items-center justify-between border-b px-6 py-3">
          <div>
            <h1 className="text-xl font-bold tracking-tight">AI Multi-Agent OS</h1>
            <p className="text-xs text-muted-foreground">Next-generation agent operating system</p>
          </div>
        </header>
        <div className="flex-1 overflow-auto p-4">
          <Tabs defaultValue="chat" className="h-full">
            <TabsList>
              <TabsTrigger value="chat">Multi-Agent Chat</TabsTrigger>
              <TabsTrigger value="workflows">Workflows</TabsTrigger>
              <TabsTrigger value="analytics">Analytics</TabsTrigger>
              <TabsTrigger value="activity">Activity</TabsTrigger>
            </TabsList>
            <div className="mt-4 h-[calc(100%-3rem)]">
              <TabsContent value="chat" className="h-full">
                <MultiAgentChat />
              </TabsContent>
              <TabsContent value="workflows" className="h-full">
                <WorkflowVisualizer />
              </TabsContent>
              <TabsContent value="analytics" className="h-full">
                <AnalyticsPanel />
              </TabsContent>
              <TabsContent value="activity" className="h-full">
                <AgentActivityFeed />
              </TabsContent>
            </div>
          </Tabs>
        </div>
      </main>
    </div>
  )
}
