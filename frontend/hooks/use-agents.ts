import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { api } from "@/lib/api"

export function useAgents() {
  return useQuery({ queryKey: ["agents"], queryFn: () => api.listAgents() })
}

export function useAgent(id: string) {
  return useQuery({ queryKey: ["agents", id], queryFn: () => api.getAgent(id), enabled: !!id })
}

export function useCreateAgent() {
  const qc = useQueryClient()
  return useMutation({ mutationFn: (data: any) => api.createAgent(data), onSuccess: () => qc.invalidateQueries({ queryKey: ["agents"] }) })
}

export function useExecuteAgent() {
  return useMutation({ mutationFn: ({ id, data }: { id: string; data: { task: string; session_id?: string } }) => api.executeAgent(id, data) })
}
