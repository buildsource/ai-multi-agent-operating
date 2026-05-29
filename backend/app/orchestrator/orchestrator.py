import asyncio
import time
from typing import Any, Optional
from datetime import datetime

from app.agents.registry import AgentRegistry
from app.agents.base import AgentContext, AgentResult
from app.agents.state_machine import AgentStateMachine, AgentState
from app.memory.manager import MemoryManager
from app.observability.tracer import Tracer
from app.events.bus import EventBus
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("agent_orchestrator")


class AgentOrchestrator:
    def __init__(self):
        self.tracer = Tracer()
        self.event_bus = EventBus()
        self.memory_manager = MemoryManager()

    async def execute_task(
        self,
        agent_id: str,
        task: str,
        session_id: Optional[str] = None,
        context: Optional[dict[str, Any]] = None,
        parent_trace_id: Optional[str] = None,
    ) -> dict[str, Any]:
        trace_id = parent_trace_id or f"trace_{datetime.now().timestamp()}"
        span_id = f"span_{datetime.now().timestamp()}_{agent_id[:8]}"

        span = await self.tracer.start_span(
            trace_id=trace_id,
            span_id=span_id,
            span_name=f"agent.execute.{agent_id[:8]}",
            span_type="agent_execution",
            agent_id=agent_id,
            input_data={"task": task, "session_id": session_id, "context": context},
        )

        agent_instance = AgentRegistry.get(agent_id)
        if not agent_instance:
            await self.tracer.end_span(span_id, error="Agent not found")
            return {"error": f"Agent {agent_id} not found", "trace_id": trace_id}

        try:
            context_obj = AgentContext(
                agent_id=agent_id,
                session_id=session_id,
                task=task,
                context=context or {},
            )

            memory = await self.memory_manager.get_relevant(
                agent_id=agent_id,
                query=task,
                limit=5,
            )
            context_obj.memory = memory

            tools = await agent_instance.get_tools()
            context_obj.tools_available = tools

            start_time = time.time()
            result = await agent_instance.execute(context_obj)
            latency_ms = int((time.time() - start_time) * 1000)
            result.latency_ms = latency_ms

            await self.memory_manager.store(
                agent_id=agent_id,
                memory_type="episodic",
                content=f"Task: {task}\nResponse: {result.content[:500]}",
                metadata={"session_id": session_id, "latency_ms": latency_ms, "tokens_used": result.tokens_used},
            )

            await self.event_bus.publish(
                event_type="agent.execution.completed",
                source="orchestrator",
                data={
                    "agent_id": agent_id,
                    "task": task[:200],
                    "latency_ms": latency_ms,
                    "tokens_used": result.tokens_used,
                    "trace_id": trace_id,
                },
                correlation_id=session_id,
            )

            await self.tracer.end_span(
                span_id,
                output_data={"content_length": len(result.content), "tokens_used": result.tokens_used},
                tokens_used=result.tokens_used,
                duration_ms=latency_ms,
            )

            return {
                "agent_id": agent_id,
                "content": result.content,
                "reasoning": result.reasoning,
                "tools_used": result.tools_used,
                "tokens_used": result.tokens_used,
                "latency_ms": result.latency_ms,
                "model_used": result.model_used,
                "confidence_score": result.confidence_score,
                "trace_id": trace_id,
            }

        except Exception as e:
            logger.error("agent_execution_failed", agent_id=agent_id, error=str(e))
            await self.tracer.end_span(span_id, error=str(e))
            return {"error": str(e), "trace_id": trace_id}

    async def execute_parallel(
        self,
        tasks: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        async def execute_single(task: dict[str, Any]) -> dict[str, Any]:
            return await self.execute_task(
                agent_id=task["agent_id"],
                task=task["task"],
                session_id=task.get("session_id"),
                context=task.get("context"),
            )

        results = await asyncio.gather(
            *[execute_single(t) for t in tasks],
            return_exceptions=True,
        )
        return [
            r if isinstance(r, dict) else {"error": str(r)}
            for r in results
        ]

    async def decompose_and_execute(
        self,
        main_task: str,
        session_id: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        orchestrator_agent = AgentRegistry.get("orchestrator")
        if not orchestrator_agent:
            return [{"error": "Orchestrator agent not available"}]

        analysis = await orchestrator_agent.execute(
            AgentContext(
                agent_id="orchestrator",
                task=f"Decompose this task into subtasks and assign to appropriate agents: {main_task}",
                session_id=session_id,
            )
        )

        import json
        try:
            subtasks = json.loads(analysis.content)
            if isinstance(subtasks, list):
                return await self.execute_parallel(subtasks)
        except (json.JSONDecodeError, TypeError):
            pass

        return [{"content": analysis.content}]

    async def get_system_status(self) -> dict[str, Any]:
        agents = AgentRegistry.list()
        return {
            "total_agents": len(agents),
            "active_agents": len([a for a in agents if hasattr(a, "agent_id")]),
            "timestamp": datetime.now().isoformat(),
        }
