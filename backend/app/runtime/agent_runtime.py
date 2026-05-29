import asyncio
import time
import uuid
from typing import Any, AsyncGenerator, Optional
from datetime import datetime

from app.agents.registry import AgentRegistry
from app.agents.base import AgentContext, AgentResult
from app.agents.state_machine import AgentStateMachine, AgentState
from app.orchestrator.orchestrator import AgentOrchestrator
from app.memory.manager import MemoryManager
from app.events.bus import EventBus
from app.websocket.manager import WebSocketManager
from app.core.logging import get_logger

logger = get_logger("agent_runtime")


class AgentRuntime:
    def __init__(self):
        self.orchestrator = AgentOrchestrator()
        self.memory_manager = MemoryManager()
        self.event_bus = EventBus()
        self.ws_manager = WebSocketManager()
        self._running_tasks: dict[str, asyncio.Task] = {}
        self._state_machines: dict[str, AgentStateMachine] = {}

    async def get_state_machine(self, agent_id: str) -> AgentStateMachine:
        if agent_id not in self._state_machines:
            self._state_machines[agent_id] = AgentStateMachine(agent_id)
            await self._state_machines[agent_id].transition_to(AgentState.IDLE)
        return self._state_machines[agent_id]

    async def run_agent(
        self,
        agent_id: str,
        task: str,
        session_id: Optional[str] = None,
        context: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        sm = await self.get_state_machine(agent_id)
        await sm.transition_to(AgentState.RUNNING)

        try:
            result = await self.orchestrator.execute_task(
                agent_id=agent_id,
                task=task,
                session_id=session_id,
                context=context,
            )
            await sm.transition_to(AgentState.IDLE)
            return result
        except Exception as e:
            await sm.fail()
            await sm.recover()
            return {"error": str(e)}

    async def run_agent_stream(
        self,
        agent_id: str,
        task: str,
        session_id: Optional[str] = None,
        context: Optional[dict[str, Any]] = None,
    ) -> AsyncGenerator[dict[str, Any], Any]:
        agent_instance = AgentRegistry.get(agent_id)
        if not agent_instance:
            yield {"error": f"Agent {agent_id} not found"}
            return

        context_obj = AgentContext(
            agent_id=agent_id,
            session_id=session_id,
            task=task,
            context=context or {},
        )

        full_content = ""
        async for chunk in agent_instance.stream_execute(context_obj):
            full_content += chunk
            yield {"type": "chunk", "content": chunk, "agent_id": agent_id}

        yield {
            "type": "complete",
            "content": full_content,
            "agent_id": agent_id,
        }

    async def run_parallel_agents(
        self,
        tasks: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        return await self.orchestrator.execute_parallel(tasks)

    async def run_multi_agent_collaboration(
        self,
        task: str,
        agent_ids: list[str],
        session_id: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        results = []
        for agent_id in agent_ids:
            agent_instance = AgentRegistry.get(agent_id)
            if not agent_instance:
                continue
            result = await self.orchestrator.execute_task(
                agent_id=agent_id,
                task=task,
                session_id=session_id,
            )
            results.append(result)
            await self.event_bus.publish(
                event_type="agent.collaboration.message",
                source="runtime",
                data={
                    "from_agent": agent_id,
                    "task": task[:200],
                    "response_preview": result.get("content", "")[:200],
                },
                correlation_id=session_id,
            )
        return results

    async def cancel_task(self, task_id: str) -> bool:
        task = self._running_tasks.get(task_id)
        if task and not task.done():
            task.cancel()
            return True
        return False

    def get_runtime_status(self) -> dict[str, Any]:
        return {
            "running_tasks": len(self._running_tasks),
            "state_machines": {
                aid: sm.get_state_info()
                for aid, sm in self._state_machines.items()
            },
            "registered_agents": len(AgentRegistry.list()),
        }
