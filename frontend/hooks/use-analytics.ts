import { useQuery } from "@tanstack/react-query"
import { api } from "@/lib/api"

export function useDashboardAnalytics(period = "24h") {
  return useQuery({ queryKey: ["analytics", "dashboard", period], queryFn: () => api.getDashboardAnalytics(period) })
}

export function useTokenAnalytics(period = "24h") {
  return useQuery({ queryKey: ["analytics", "tokens", period], queryFn: () => api.getTokenAnalytics(period) })
}

export function useCostAnalytics(period = "24h") {
  return useQuery({ queryKey: ["analytics", "cost", period], queryFn: () => api.getCostAnalytics(period) })
}

export function useLatencyAnalytics(period = "24h") {
  return useQuery({ queryKey: ["analytics", "latency", period], queryFn: () => api.getLatencyAnalytics(period) })
}
