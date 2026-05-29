from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.database.models import MemoryEntry

router = APIRouter()


class MemoryResponse(BaseModel):
    id: str
    agent_id: str | None
    session_id: str | None
    memory_type: str
    content: str
    importance: float
    metadata: dict[str, Any] | None
    created_at: str
    expires_at: str | None


class MemoryCreate(BaseModel):
    agent_id: str | None = None
    session_id: str | None = None
    memory_type: str = "semantic"
    content: str
    importance: float = 0.5
    metadata: dict[str, Any] | None = None
    expires_at: str | None = None


@router.get("", response_model=list[MemoryResponse])
async def list_memory(
    agent_id: str | None = None,
    session_id: str | None = None,
    memory_type: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(MemoryEntry)
    if agent_id:
        query = query.where(MemoryEntry.agent_id == agent_id)
    if session_id:
        query = query.where(MemoryEntry.session_id == session_id)
    if memory_type:
        query = query.where(MemoryEntry.memory_type == memory_type)
    query = query.offset(skip).limit(limit).order_by(MemoryEntry.created_at.desc())
    result = await db.execute(query)
    entries = result.scalars().all()
    return [
        MemoryResponse(
            id=e.id, agent_id=e.agent_id, session_id=e.session_id,
            memory_type=e.memory_type, content=e.content,
            importance=e.importance, metadata=e.metadata_,
            created_at=e.created_at.isoformat(),
            expires_at=e.expires_at.isoformat() if e.expires_at else None,
        )
        for e in entries
    ]


@router.post("", response_model=MemoryResponse, status_code=201)
async def create_memory(
    request: MemoryCreate,
    db: AsyncSession = Depends(get_db),
):
    entry = MemoryEntry(
        agent_id=request.agent_id,
        session_id=request.session_id,
        memory_type=request.memory_type,
        content=request.content,
        importance=request.importance,
        metadata_=request.metadata or {},
    )
    db.add(entry)
    await db.flush()
    await db.refresh(entry)
    return MemoryResponse(
        id=entry.id, agent_id=entry.agent_id,
        session_id=entry.session_id, memory_type=entry.memory_type,
        content=entry.content, importance=entry.importance,
        metadata=entry.metadata_,
        created_at=entry.created_at.isoformat(),
        expires_at=entry.expires_at.isoformat() if entry.expires_at else None,
    )


@router.delete("/{memory_id}", status_code=204)
async def delete_memory(
    memory_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(MemoryEntry).where(MemoryEntry.id == memory_id)
    )
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Memory entry not found")
    await db.delete(entry)
