from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.database.models import Message, Session

router = APIRouter()


class MessageResponse(BaseModel):
    id: str
    content: str
    role: str
    agent_id: str | None
    session_id: str
    reasoning: str | None
    tools_used: list[Any] | None
    tokens_used: int | None
    latency_ms: int | None
    model_used: str | None
    confidence_score: float | None
    created_at: str


class SendMessageRequest(BaseModel):
    content: str
    agent_id: str | None = None


@router.get("/session/{session_id}", response_model=list[MessageResponse])
async def get_session_messages(
    session_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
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
    query = (
        select(Message)
        .where(Message.session_id == session_id)
        .offset(skip)
        .limit(limit)
        .order_by(Message.created_at.asc())
    )
    result = await db.execute(query)
    messages = result.scalars().all()
    return [
        MessageResponse(
            id=m.id, content=m.content, role=m.role,
            agent_id=m.agent_id, session_id=m.session_id,
            reasoning=m.reasoning, tools_used=m.tools_used,
            tokens_used=m.tokens_used, latency_ms=m.latency_ms,
            model_used=m.model_used, confidence_score=m.confidence_score,
            created_at=m.created_at.isoformat(),
        )
        for m in messages
    ]


@router.post("/session/{session_id}", response_model=MessageResponse, status_code=201)
async def send_message(
    session_id: str,
    request: SendMessageRequest,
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
    msg = Message(
        content=request.content,
        role="user",
        session_id=session_id,
        agent_id=request.agent_id,
    )
    db.add(msg)
    await db.flush()
    await db.refresh(msg)
    return MessageResponse(
        id=msg.id, content=msg.content, role=msg.role,
        agent_id=msg.agent_id, session_id=msg.session_id,
        reasoning=msg.reasoning, tools_used=msg.tools_used,
        tokens_used=msg.tokens_used, latency_ms=msg.latency_ms,
        model_used=msg.model_used, confidence_score=msg.confidence_score,
        created_at=msg.created_at.isoformat(),
    )
