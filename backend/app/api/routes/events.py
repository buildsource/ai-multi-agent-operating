from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.database.models import Event

router = APIRouter()


class EventCreate(BaseModel):
    event_type: str
    source: str
    data: dict[str, Any] | None = None
    correlation_id: str | None = None


class EventResponse(BaseModel):
    id: str
    event_type: str
    source: str
    data: dict[str, Any] | None
    correlation_id: str | None
    created_at: str


@router.get("", response_model=list[EventResponse])
async def list_events(
    event_type: str | None = None,
    source: str | None = None,
    correlation_id: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(Event)
    if event_type:
        query = query.where(Event.event_type == event_type)
    if source:
        query = query.where(Event.source == source)
    if correlation_id:
        query = query.where(Event.correlation_id == correlation_id)
    query = query.offset(skip).limit(limit).order_by(Event.created_at.desc())
    result = await db.execute(query)
    events = result.scalars().all()
    return [
        EventResponse(
            id=e.id, event_type=e.event_type, source=e.source,
            data=e.data, correlation_id=e.correlation_id,
            created_at=e.created_at.isoformat(),
        )
        for e in events
    ]


@router.post("", response_model=EventResponse, status_code=201)
async def create_event(
    request: EventCreate,
    db: AsyncSession = Depends(get_db),
):
    event = Event(
        event_type=request.event_type,
        source=request.source,
        data=request.data or {},
        correlation_id=request.correlation_id,
    )
    db.add(event)
    await db.flush()
    await db.refresh(event)
    return EventResponse(
        id=event.id, event_type=event.event_type,
        source=event.source, data=event.data,
        correlation_id=event.correlation_id,
        created_at=event.created_at.isoformat(),
    )
