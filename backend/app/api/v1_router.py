from fastapi import APIRouter

from app.api.routes import auth, agents, sessions, messages, workflows, tools, memory, rag, analytics, observability, events, admin

api_v1 = APIRouter(prefix="/api/v1")

api_v1.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_v1.include_router(agents.router, prefix="/agents", tags=["Agents"])
api_v1.include_router(sessions.router, prefix="/sessions", tags=["Sessions"])
api_v1.include_router(messages.router, prefix="/messages", tags=["Messages"])
api_v1.include_router(workflows.router, prefix="/workflows", tags=["Workflows"])
api_v1.include_router(tools.router, prefix="/tools", tags=["Tools"])
api_v1.include_router(memory.router, prefix="/memory", tags=["Memory"])
api_v1.include_router(rag.router, prefix="/rag", tags=["RAG"])
api_v1.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_v1.include_router(observability.router, prefix="/observability", tags=["Observability"])
api_v1.include_router(events.router, prefix="/events", tags=["Events"])
api_v1.include_router(admin.router, prefix="/admin", tags=["Admin"])
