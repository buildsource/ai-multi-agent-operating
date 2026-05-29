"use client"

import { useStore } from "@/stores/use-store"
import { cn } from "@/lib/utils"
import { Bot, Workflow, BarChart3, Activity, Settings, LogOut, PanelLeft } from "lucide-react"
import { useRouter } from "next/navigation"

const navItems = [
  { icon: Bot, label: "Agents", value: "chat" },
  { icon: Workflow, label: "Workflows", value: "workflows" },
  { icon: BarChart3, label: "Analytics", value: "analytics" },
  { icon: Activity, label: "Activity", value: "activity" },
]

export function Sidebar() {
  const { sidebarOpen, toggleSidebar, logout } = useStore()
  const router = useRouter()

  return (
    <aside className={cn("flex flex-col border-r bg-sidebar text-sidebar-foreground transition-all", sidebarOpen ? "w-56" : "w-12")}>
      <div className="flex h-12 items-center justify-between border-b border-sidebar-border px-3">
        {sidebarOpen && <span className="text-xs font-semibold">AI OS</span>}
        <button onClick={toggleSidebar} className="rounded-md p-1 hover:bg-sidebar-accent">
          <PanelLeft className="h-4 w-4" />
        </button>
      </div>
      <nav className="flex-1 space-y-1 p-2">
        {navItems.map((item) => (
          <button
            key={item.value}
            className="flex w-full items-center gap-3 rounded-md px-2 py-2 text-sm hover:bg-sidebar-accent"
          >
            <item.icon className="h-4 w-4 shrink-0" />
            {sidebarOpen && <span>{item.label}</span>}
          </button>
        ))}
      </nav>
      <div className="border-t border-sidebar-border p-2">
        <button onClick={() => { logout(); router.push("/login") }} className="flex w-full items-center gap-3 rounded-md px-2 py-2 text-sm hover:bg-sidebar-accent">
          <LogOut className="h-4 w-4" />
          {sidebarOpen && <span>Logout</span>}
        </button>
      </div>
    </aside>
  )
}
