from typing import Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text
from datetime import datetime, timedelta

from app.core.deps import get_db
from app.database.models import TraceSpan

router = APIRouter()


@router.get("/traces")
async def get_traces(
    trace_id: str | None = None,
    span_type: str | None = None,
    status: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(TraceSpan)
    if trace_id:
        query = query.where(TraceSpan.trace_id == trace_id)
    if span_type:
        query = query.where(TraceSpan.span_type == span_type)
    if status:
        query = query.where(TraceSpan.status == status)
    query = query.offset(skip).limit(limit).order_by(TraceSpan.start_time.desc())
    result = await db.execute(query)
    spans = result.scalars().all()
    return [
        {
            "id": s.id,
            "trace_id": s.trace_id,
            "parent_span_id": s.parent_span_id,
            "span_name": s.span_name,
            "span_type": s.span_type,
            "agent_id": s.agent_id,
            "workflow_id": s.workflow_id,
            "status": s.status,
            "start_time": s.start_time.isoformat(),
            "end_time": s.end_time.isoformat() if s.end_time else None,
            "duration_ms": s.duration_ms,
            "tokens_used": s.tokens_used,
            "cost": s.cost,
            "error": s.error,
        }
        for s in spans
    ]


@router.get("/traces/{trace_id}/tree")
async def get_trace_tree(
    trace_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TraceSpan)
        .where(TraceSpan.trace_id == trace_id)
        .order_by(TraceSpan.start_time)
    )
    spans = result.scalars().all()

    span_map = {}
    for s in spans:
        span_map[s.id] = {
            "id": s.id,
            "span_name": s.span_name,
            "span_type": s.span_type,
            "duration_ms": s.duration_ms,
            "status": s.status,
            "children": [],
        }
    roots = []
    for s in spans:
        if s.parent_span_id and s.parent_span_id in span_map:
            span_map[s.parent_span_id]["children"].append(span_map[s.id])
        else:
            roots.append(span_map[s.id])
    return {"trace_id": trace_id, "spans": roots}


@router.get("/health")
async def get_system_health(
    db: AsyncSession = Depends(get_db),
):
    from app.core.deps import redis_client
    db_ok = True
    redis_ok = True
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    try:
        await redis_client.ping()
    except Exception:
        redis_ok = False
    return {
        "status": "healthy" if (db_ok and redis_ok) else "degraded",
        "database": "up" if db_ok else "down",
        "redis": "up" if redis_ok else "down",
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/system-info")
async def get_system_info():
    import platform
    import os
    return {
        "app_name": "AI Multi-Agent OS",
        "version": "0.1.0",
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "environment": os.getenv("APP_ENV", "development"),
    }
