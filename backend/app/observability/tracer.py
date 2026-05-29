import time
import uuid
from typing import Any, Optional
from datetime import datetime

from app.core.deps import async_session_factory
from app.database.models import TraceSpan
from app.core.logging import get_logger

logger = get_logger("tracer")


class Tracer:
    async def start_span(
        self,
        trace_id: str,
        span_id: str,
        span_name: str,
        span_type: str = "general",
        agent_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        execution_id: Optional[str] = None,
        parent_span_id: Optional[str] = None,
        input_data: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        span = {
            "id": span_id,
            "trace_id": trace_id,
            "parent_span_id": parent_span_id,
            "span_name": span_name,
            "span_type": span_type,
            "agent_id": agent_id,
            "workflow_id": workflow_id,
            "execution_id": execution_id,
            "status": "ok",
            "start_time": datetime.now(),
            "input_data": input_data or {},
        }
        async with async_session_factory() as session:
            db_span = TraceSpan(
                id=span_id,
                trace_id=trace_id,
                parent_span_id=parent_span_id,
                span_name=span_name,
                span_type=span_type,
                agent_id=agent_id,
                workflow_id=workflow_id,
                execution_id=execution_id,
                start_time=span["start_time"],
                input_data=input_data or {},
            )
            session.add(db_span)
            await session.commit()
        return span

    async def end_span(
        self,
        span_id: str,
        output_data: Optional[dict[str, Any]] = None,
        error: Optional[str] = None,
        tokens_used: Optional[int] = None,
        cost: Optional[float] = None,
        duration_ms: Optional[int] = None,
    ) -> None:
        async with async_session_factory() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(TraceSpan).where(TraceSpan.id == span_id)
            )
            span = result.scalar_one_or_none()
            if not span:
                return
            span.end_time = datetime.now()
            span.output_data = output_data or {}
            span.tokens_used = tokens_used
            span.cost = cost
            span.duration_ms = duration_ms or int(
                (span.end_time - span.start_time).total_seconds() * 1000
            )
            if error:
                span.status = "error"
                span.error = error
            await session.commit()

    async def create_trace(
        self,
        agent_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
    ) -> str:
        trace_id = str(uuid.uuid4())
        root_span_id = f"root_{trace_id[:8]}"
        await self.start_span(
            trace_id=trace_id,
            span_id=root_span_id,
            span_name="root",
            span_type="root",
            agent_id=agent_id,
            workflow_id=workflow_id,
        )
        await self.end_span(root_span_id)
        return trace_id

    async def get_trace(self, trace_id: str) -> list[dict[str, Any]]:
        async with async_session_factory() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(TraceSpan)
                .where(TraceSpan.trace_id == trace_id)
                .order_by(TraceSpan.start_time)
            )
            spans = result.scalars().all()
            return [
                {
                    "id": s.id,
                    "trace_id": s.trace_id,
                    "parent_span_id": s.parent_span_id,
                    "span_name": s.span_name,
                    "span_type": s.span_type,
                    "status": s.status,
                    "duration_ms": s.duration_ms,
                    "tokens_used": s.tokens_used,
                    "cost": s.cost,
                    "error": s.error,
                    "start_time": s.start_time.isoformat(),
                    "end_time": s.end_time.isoformat() if s.end_time else None,
                }
                for s in spans
            ]
