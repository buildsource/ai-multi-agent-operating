import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { api } from "@/lib/api"

export function useWorkflows() {
  return useQuery({ queryKey: ["workflows"], queryFn: () => api.listWorkflows() })
}

export function useCreateWorkflow() {
  const qc = useQueryClient()
  return useMutation({ mutationFn: (data: any) => api.createWorkflow(data), onSuccess: () => qc.invalidateQueries({ queryKey: ["workflows"] }) })
}
