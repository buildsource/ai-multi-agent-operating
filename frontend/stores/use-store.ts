import { create } from "zustand"
import { devtools } from "zustand/middleware"

interface Agent {
  id: string; name: string; type: string; status: string; model: string
}

interface Message {
  id: string; content: string; role: string; agent_id?: string; session_id: string
  reasoning?: string; tools_used?: any[]; tokens_used?: number; latency_ms?: number
  model_used?: string; created_at: string
}

interface Workflow {
  id: string; name: string; status: string; description?: string; definition?: any; created_at: string
}

interface AppState {
  token: string | null; user: any | null
  setAuth: (token: string, user: any) => void; logout: () => void
  agents: Agent[]; setAgents: (agents: Agent[]) => void
  addAgent: (agent: Agent) => void; updateAgentStatus: (id: string, status: string) => void
  currentSessionId: string | null; setCurrentSessionId: (id: string | null) => void
  messages: Message[]; setMessages: (messages: Message[]) => void
  addMessage: (message: Message) => void; appendToLastMessage: (content: string) => void
  workflows: Workflow[]; setWorkflows: (workflows: Workflow[]) => void; addWorkflow: (workflow: Workflow) => void
  sidebarOpen: boolean; toggleSidebar: () => void
}

export const useStore = create<AppState>()(
  devtools(
    (set) => ({
      token: null, user: null,
      setAuth: (token, user) => set({ token, user }),
      logout: () => { localStorage.removeItem("token"); set({ token: null, user: null }) },
      agents: [], setAgents: (agents) => set({ agents }),
      addAgent: (agent) => set((s) => ({ agents: [...s.agents, agent] })),
      updateAgentStatus: (id, status) => set((s) => ({ agents: s.agents.map((a) => a.id === id ? { ...a, status } : a) })),
      currentSessionId: null, setCurrentSessionId: (id) => set({ currentSessionId: id }),
      messages: [], setMessages: (messages) => set({ messages }),
      addMessage: (message) => set((s) => ({ messages: [...s.messages, message] })),
      appendToLastMessage: (content) => set((s) => {
        const msgs = [...s.messages]; const last = msgs[msgs.length - 1]
        if (last) msgs[msgs.length - 1] = { ...last, content: last.content + content }
        return { messages: msgs }
      }),
      workflows: [], setWorkflows: (workflows) => set({ workflows }),
      addWorkflow: (workflow) => set((s) => ({ workflows: [...s.workflows, workflow] })),
      sidebarOpen: true, toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
    }),
    { name: "ai-multi-agent-os" }
  )
)
