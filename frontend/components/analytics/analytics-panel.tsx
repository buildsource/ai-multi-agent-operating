"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { useDashboardAnalytics, useTokenAnalytics, useLatencyAnalytics } from "@/hooks/use-analytics"
import { formatNumber } from "@/lib/utils"
import { BarChart3, MessageSquare, Workflow, Wrench, Brain } from "lucide-react"

export function AnalyticsPanel() {
  const { data: dashboard } = useDashboardAnalytics()
  const { data: tokenData } = useTokenAnalytics()
  const { data: latency } = useLatencyAnalytics()

  const stats = [
    { icon: MessageSquare, label: "Messages", value: dashboard?.total_messages || 0 },
    { icon: Workflow, label: "Workflows", value: dashboard?.total_workflows || 0 },
    { icon: Wrench, label: "Tool Calls", value: dashboard?.total_tool_calls || 0 },
    { icon: Brain, label: "Tokens", value: formatNumber(dashboard?.total_tokens || 0) },
  ]

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        {stats.map((stat) => (
          <Card key={stat.label}>
            <CardContent className="flex items-center gap-3 p-4">
              <stat.icon className="h-5 w-5 text-muted-foreground" />
              <div>
                <p className="text-xs text-muted-foreground">{stat.label}</p>
                <p className="text-lg font-bold">{stat.value}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
      <Card>
        <CardHeader>
          <CardTitle className="text-sm">Latency</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-3 gap-4 text-center">
            <div>
              <p className="text-xs text-muted-foreground">P50</p>
              <p className="text-lg font-bold">{latency?.p50_ms || 0}ms</p>
            </div>
            <div>
              <p className="text-xs text-muted-foreground">P95</p>
              <p className="text-lg font-bold">{latency?.p95_ms || 0}ms</p>
            </div>
            <div>
              <p className="text-xs text-muted-foreground">P99</p>
              <p className="text-lg font-bold">{latency?.p99_ms || 0}ms</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
