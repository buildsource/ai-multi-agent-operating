const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = typeof window !== "undefined" ? localStorage.getItem("token") : null
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> || {}),
  }
  if (token) headers["Authorization"] = `Bearer ${token}`
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ message: res.statusText }))
    throw new Error(err.detail || err.message || "API Error")
  }
  return res.json()
}

export const api = {
  login: (username: string, password: string) =>
    request<{ access_token: string; user: any }>("/api/v1/auth/login", { method: "POST", body: JSON.stringify({ username, password }) }),
  register: (data: { email: string; username: string; password: string; full_name?: string }) =>
    request<{ access_token: string; user: any }>("/api/v1/auth/register", { method: "POST", body: JSON.stringify(data) }),
  getMe: () => request<any>("/api/v1/auth/me"),
  listAgents: (params?: Record<string, string>) => {
    const qs = params ? "?" + new URLSearchParams(params).toString() : ""
    return request<any[]>("/api/v1/agents" + qs)
  },
  getAgent: (id: string) => request<any>(`/api/v1/agents/${id}`),
  createAgent: (data: any) => request<any>("/api/v1/agents", { method: "POST", body: JSON.stringify(data) }),
  executeAgent: (id: string, data: { task: string; session_id?: string; context?: any }) =>
    request<any>(`/api/v1/agents/${id}/execute`, { method: "POST", body: JSON.stringify(data) }),
  listSessions: () => request<any[]>("/api/v1/sessions"),
  createSession: (data?: any) => request<any>("/api/v1/sessions", { method: "POST", body: JSON.stringify(data || {}) }),
  getMessages: (sessionId: string) => request<any[]>(`/api/v1/messages/session/${sessionId}`),
  sendMessage: (sessionId: string, data: { content: string; agent_id?: string }) =>
    request<any>(`/api/v1/messages/session/${sessionId}`, { method: "POST", body: JSON.stringify(data) }),
  listWorkflows: () => request<any[]>("/api/v1/workflows"),
  getWorkflow: (id: string) => request<any>(`/api/v1/workflows/${id}`),
  createWorkflow: (data: any) => request<any>("/api/v1/workflows", { method: "POST", body: JSON.stringify(data) }),
  listTools: () => request<any[]>("/api/v1/tools"),
  getDashboardAnalytics: (period = "24h") => request<any>(`/api/v1/analytics/dashboard?period=${period}`),
  getTokenAnalytics: (period = "24h") => request<any>(`/api/v1/analytics/tokens?period=${period}`),
  getCostAnalytics: (period = "24h") => request<any>(`/api/v1/analytics/cost?period=${period}`),
  getLatencyAnalytics: (period = "24h") => request<any>(`/api/v1/analytics/latency?period=${period}`),
  getTraces: (params?: Record<string, string>) => {
    const qs = params ? "?" + new URLSearchParams(params).toString() : ""
    return request<any[]>(`/api/v1/observability/traces${qs}`)
  },
  getHealth: () => request<any>("/api/v1/observability/health"),
}
