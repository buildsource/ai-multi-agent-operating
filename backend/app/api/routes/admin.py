from typing import Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.deps import get_db, get_current_user, require_role
from app.database.models import User, Agent, Workflow, Tool, Message, Session

router = APIRouter(dependencies=[Depends(require_role("admin"))])


@router.get("/stats")
async def get_admin_stats(
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    total_users = await db.scalar(select(func.count(User.id)))
    total_agents = await db.scalar(select(func.count(Agent.id)))
    total_workflows = await db.scalar(select(func.count(Workflow.id)))
    total_tools = await db.scalar(select(func.count(Tool.id)))
    total_messages = await db.scalar(select(func.count(Message.id)))
    total_sessions = await db.scalar(select(func.count(Session.id)))
    return {
        "total_users": total_users or 0,
        "total_agents": total_agents or 0,
        "total_workflows": total_workflows or 0,
        "total_tools": total_tools or 0,
        "total_messages": total_messages or 0,
        "total_sessions": total_sessions or 0,
    }


@router.get("/users")
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(
        select(User).offset(skip).limit(limit).order_by(User.created_at.desc())
    )
    users = result.scalars().all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "username": u.username,
            "full_name": u.full_name,
            "role": u.role,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]
