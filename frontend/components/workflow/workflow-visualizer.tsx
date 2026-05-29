"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Badge } from "@/components/ui/badge"
import { useWorkflows } from "@/hooks/use-workflows"
import { Workflow, Plus } from "lucide-react"

export function WorkflowVisualizer() {
  const { data: workflows, isLoading } = useWorkflows()

  return (
    <Card className="h-full">
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm">Workflows</CardTitle>
          <button className="flex items-center gap-1 rounded-md bg-primary px-3 py-1.5 text-xs text-primary-foreground">
            <Plus className="h-3 w-3" /> New Workflow
          </button>
        </div>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading workflows...</p>
        ) : workflows && workflows.length > 0 ? (
          <ScrollArea className="h-[350px]">
            <div className="space-y-2">
              {workflows.map((wf: any) => (
                <div key={wf.id} className="flex items-center gap-3 rounded-lg border p-3">
                  <Workflow className="h-4 w-4 text-muted-foreground" />
                  <div className="flex-1">
                    <p className="text-sm font-medium">{wf.name}</p>
                    <p className="text-xs text-muted-foreground">{wf.description || "No description"}</p>
                  </div>
                  <Badge variant={wf.status === "completed" ? "success" : wf.status === "running" ? "warning" : "secondary"}>
                    {wf.status}
                  </Badge>
                </div>
              ))}
            </div>
          </ScrollArea>
        ) : (
          <div className="flex flex-col items-center justify-center py-12 text-center">
            <Workflow className="mb-2 h-8 w-8 text-muted-foreground" />
            <p className="text-sm text-muted-foreground">No workflows yet</p>
            <p className="text-xs text-muted-foreground">Create your first workflow to get started</p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
