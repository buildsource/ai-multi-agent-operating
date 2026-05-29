from typing import Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text
from datetime import datetime, timedelta

from app.core.deps import get_db, get_current_user
from app.database.models import MetricEvent, Message, WorkflowExecution, ToolExecution

router = APIRouter()


@router.get("/dashboard")
async def get_analytics_dashboard(
    period: str = Query("24h"),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    hours = 24 if period == "24h" else (7 * 24 if period == "7d" else 30 * 24)
    since = datetime.now() - timedelta(hours=hours)

    total_messages = await db.scalar(
        select(func.count(Message.id)).where(Message.created_at >= since)
    )
    total_workflows = await db.scalar(
        select(func.count(WorkflowExecution.id)).where(WorkflowExecution.created_at >= since)
    )
    total_tool_calls = await db.scalar(
        select(func.count(ToolExecution.id)).where(ToolExecution.created_at >= since)
    )
    total_tokens = await db.scalar(
        select(func.coalesce(func.sum(Message.tokens_used), 0)).where(Message.created_at >= since)
    )

    return {
        "period": period,
        "total_messages": total_messages or 0,
        "total_workflows": total_workflows or 0,
        "total_tool_calls": total_tool_calls or 0,
        "total_tokens": total_tokens or 0,
    }


@router.get("/tokens")
async def get_token_usage(
    period: str = Query("24h"),
    db: AsyncSession = Depends(get_db),
):
    hours = 24 if period == "24h" else (7 * 24 if period == "7d" else 30 * 24)
    since = datetime.now() - timedelta(hours=hours)
    rows = await db.execute(
        select(
            func.date_trunc("hour", Message.created_at).label("hour"),
            func.sum(Message.tokens_used).label("tokens"),
            func.count(Message.id).label("count"),
        )
        .where(Message.created_at >= since)
        .group_by(text("hour"))
        .order_by(text("hour"))
    )
    return [{"timestamp": row.hour.isoformat(), "tokens": row.tokens or 0, "count": row.count} for row in rows]


@router.get("/cost")
async def get_cost_analytics(
    period: str = Query("24h"),
    db: AsyncSession = Depends(get_db),
):
    hours = 24 if period == "24h" else (7 * 24 if period == "7d" else 30 * 24)
    since = datetime.now() - timedelta(hours=hours)
    rows = await db.execute(
        select(
            func.date_trunc("hour", Message.created_at).label("hour"),
            func.sum(Message.tokens_used).label("tokens"),
        )
        .where(Message.created_at >= since)
        .group_by(text("hour"))
        .order_by(text("hour"))
    )
    return [
        {
            "timestamp": row.hour.isoformat(),
            "tokens": row.tokens or 0,
            "estimated_cost": (row.tokens or 0) * 0.00001,
        }
        for row in rows
    ]


@router.get("/latency")
async def get_latency_analytics(
    period: str = Query("24h"),
    db: AsyncSession = Depends(get_db),
):
    hours = 24 if period == "24h" else (7 * 24 if period == "7d" else 30 * 24)
    since = datetime.now() - timedelta(hours=hours)
    result = await db.execute(
        select(
            func.avg(Message.latency_ms).label("avg_latency"),
            func.percentile_cont(0.5).within_group(Message.latency_ms).label("p50"),
            func.percentile_cont(0.95).within_group(Message.latency_ms).label("p95"),
            func.percentile_cont(0.99).within_group(Message.latency_ms).label("p99"),
        ).where(Message.created_at >= since, Message.latency_ms.isnot(None))
    )
    row = result.one()
    return {
        "avg_latency_ms": round(row.avg_latency or 0, 2),
        "p50_ms": round(row.p50 or 0, 2),
        "p95_ms": round(row.p95 or 0, 2),
        "p99_ms": round(row.p99 or 0, 2),
    }
