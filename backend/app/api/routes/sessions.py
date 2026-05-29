from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.database.models import Session

router = APIRouter()


class SessionCreate(BaseModel):
    title: str = "New Session"
    agent_id: str | None = None
    context: dict[str, Any] | None = None


class SessionResponse(BaseModel):
    id: str
    title: str
    status: str
    agent_id: str | None
    created_at: str
    updated_at: str


@router.get("", response_model=list[SessionResponse])
async def list_sessions(
    status: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    query = select(Session).where(Session.user_id == current_user["sub"])
    if status:
        query = query.where(Session.status == status)
    query = query.offset(skip).limit(limit).order_by(Session.updated_at.desc())
    result = await db.execute(query)
    sessions = result.scalars().all()
    return [
        SessionResponse(
            id=s.id, title=s.title, status=s.status,
            agent_id=s.agent_id,
            created_at=s.created_at.isoformat(),
            updated_at=s.updated_at.isoformat(),
        )
        for s in sessions
    ]


@router.post("", response_model=SessionResponse, status_code=201)
async def create_session(
    request: SessionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    session = Session(
        title=request.title,
        agent_id=request.agent_id,
        context=request.context or {},
        user_id=current_user["sub"],
    )
    db.add(session)
    await db.flush()
    await db.refresh(session)
    return SessionResponse(
        id=session.id, title=session.title,
        status=session.status, agent_id=session.agent_id,
        created_at=session.created_at.isoformat(),
        updated_at=session.updated_at.isoformat(),
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == current_user["sub"],
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionResponse(
        id=session.id, title=session.title,
        status=session.status, agent_id=session.agent_id,
        created_at=session.created_at.isoformat(),
        updated_at=session.updated_at.isoformat(),
    )


@router.delete("/{session_id}", status_code=204)
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == current_user["sub"],
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    await db.delete(session)
