from typing import Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import async_session_factory
from app.database.models import MetricEvent, TraceSpan, Message
from app.core.logging import get_logger

logger = get_logger("analytics_tracker")


class AnalyticsTracker:
    @staticmethod
    async def track_metric(
        metric_name: str,
        value: float,
        metric_type: str = "counter",
        tags: Optional[dict[str, Any]] = None,
        agent_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
    ) -> None:
        async with async_session_factory() as session:
            event = MetricEvent(
                metric_name=metric_name,
                value=value,
                metric_type=metric_type,
                tags=tags or {},
                agent_id=agent_id,
                workflow_id=workflow_id,
                timestamp=datetime.now(),
            )
            session.add(event)
            await session.commit()

    @staticmethod
    async def track_token_usage(
        tokens: int,
        model: str,
        agent_id: Optional[str] = None,
        cost: Optional[float] = None,
    ) -> None:
        await AnalyticsTracker.track_metric(
            metric_name="token_usage",
            value=float(tokens),
            metric_type="counter",
            tags={"model": model, "cost": str(cost or 0)},
            agent_id=agent_id,
        )

    @staticmethod
    async def track_latency(
        latency_ms: int,
        operation: str,
        agent_id: Optional[str] = None,
    ) -> None:
        await AnalyticsTracker.track_metric(
            metric_name=f"latency.{operation}",
            value=float(latency_ms),
            metric_type="gauge",
            tags={"operation": operation},
            agent_id=agent_id,
        )

    @staticmethod
    async def track_workflow_execution(
        workflow_id: str,
        duration_ms: int,
        status: str,
        steps_count: int,
    ) -> None:
        await AnalyticsTracker.track_metric(
            metric_name="workflow.execution",
            value=float(duration_ms),
            metric_type="histogram",
            tags={"workflow_id": workflow_id, "status": status, "steps": str(steps_count)},
            workflow_id=workflow_id,
        )

    @staticmethod
    async def track_agent_execution(
        agent_id: str,
        duration_ms: int,
        tokens_used: int,
        success: bool,
    ) -> None:
        await AnalyticsTracker.track_metric(
            metric_name="agent.execution",
            value=float(duration_ms),
            metric_type="histogram",
            tags={"agent_id": agent_id, "success": str(success), "tokens": str(tokens_used)},
            agent_id=agent_id,
        )

    @staticmethod
    async def get_agent_stats(
        agent_id: str,
        limit: int = 100,
    ) -> dict[str, Any]:
        async with async_session_factory() as session:
            from sqlalchemy import select, func
            msg_result = await session.execute(
                select(
                    func.count(Message.id),
                    func.coalesce(func.sum(Message.tokens_used), 0),
                    func.avg(Message.latency_ms),
                ).where(Message.agent_id == agent_id)
            )
            count, tokens, avg_latency = msg_result.one()
            return {
                "agent_id": agent_id,
                "total_messages": count,
                "total_tokens": tokens,
                "avg_latency_ms": round(float(avg_latency or 0), 2),
            }
