import asyncio
import time
import uuid
from typing import Any, Optional
from datetime import datetime

from app.database.models import Workflow, WorkflowStatus, WorkflowExecution, WorkflowStep
from app.orchestrator.orchestrator import AgentOrchestrator
from app.events.bus import EventBus
from app.core.logging import get_logger

logger = get_logger("workflow_engine")


class WorkflowEngine:
    def __init__(self):
        self.orchestrator = AgentOrchestrator()
        self.event_bus = EventBus()

    async def execute_workflow(
        self,
        workflow: Workflow,
        input_data: Optional[dict[str, Any]] = None,
        session_id: Optional[str] = None,
    ) -> dict[str, Any]:
        execution_id = str(uuid.uuid4())
        start_time = time.time()

        await self.event_bus.publish(
            event_type="workflow.started",
            source="workflow_engine",
            data={"workflow_id": workflow.id, "execution_id": execution_id},
            correlation_id=session_id,
        )

        definition = workflow.definition or {"nodes": [], "edges": []}
        nodes = definition.get("nodes", [])
        edges = definition.get("edges", [])

        node_map = {n["id"]: n for n in nodes}
        edge_map: dict[str, list[str]] = {}
        for edge in edges:
            src = edge["source"]
            tgt = edge["target"]
            if src not in edge_map:
                edge_map[src] = []
            edge_map[src].append(tgt)

        results: dict[str, Any] = {}
        completed_nodes: set[str] = set()
        entry_nodes = [n["id"] for n in nodes if not any(e["target"] == n["id"] for e in edges)]

        async def execute_node(node_id: str) -> None:
            node = node_map.get(node_id)
            if not node:
                return
            node_type = node.get("type", "agent")
            node_config = node.get("config", {})

            step_start = time.time()
            step_result = {"status": "completed", "output": None, "error": None}

            try:
                if node_type == "agent":
                    agent_id = node_config.get("agent_id", "")
                    task = node_config.get("task", input_data.get("task", ""))
                    result = await self.orchestrator.execute_task(
                        agent_id=agent_id,
                        task=task,
                        session_id=session_id,
                        context=input_data,
                    )
                    step_result["output"] = result
                elif node_type == "tool":
                    from app.tools.registry import ToolRegistry
                    tool_name = node_config.get("tool", "")
                    params = {**input_data, **node_config.get("params", {})}
                    result = await ToolRegistry.execute(tool_name, params)
                    step_result["output"] = result.output
                elif node_type == "condition":
                    condition = node_config.get("condition", "")
                    step_result["output"] = {"condition_met": True}
                elif node_type == "trigger":
                    step_result["output"] = {"triggered": True}
                else:
                    step_result["output"] = {"note": f"Unknown node type: {node_type}"}

            except Exception as e:
                step_result["status"] = "failed"
                step_result["error"] = str(e)
                logger.error("workflow_step_failed", node_id=node_id, error=str(e))

            step_duration = int((time.time() - step_start) * 1000)
            results[node_id] = {
                **step_result,
                "duration_ms": step_duration,
                "node_type": node_type,
            }
            completed_nodes.add(node_id)

        tasks = [execute_node(nid) for nid in entry_nodes]
        await asyncio.gather(*tasks)

        total_duration = int((time.time() - start_time) * 1000)

        await self.event_bus.publish(
            event_type="workflow.completed",
            source="workflow_engine",
            data={
                "workflow_id": workflow.id,
                "execution_id": execution_id,
                "duration_ms": total_duration,
                "node_count": len(nodes),
            },
            correlation_id=session_id,
        )

        return {
            "execution_id": execution_id,
            "workflow_id": workflow.id,
            "status": "completed",
            "duration_ms": total_duration,
            "results": results,
        }

    async def execute_workflow_definition(
        self,
        definition: dict[str, Any],
        input_data: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        nodes = definition.get("nodes", [])
        edges = definition.get("edges", [])
        node_map = {n["id"]: n for n in nodes}
        edge_map: dict[str, list[str]] = {}
        for edge in edges:
            src = edge["source"]
            tgt = edge["target"]
            if src not in edge_map:
                edge_map[src] = []
            edge_map[src].append(tgt)

        results: dict[str, Any] = {}
        completed_nodes: set[str] = set()
        entry_nodes = [n["id"] for n in nodes if not any(e["target"] == n["id"] for e in edges)]

        async def execute_node(node_id: str) -> None:
            node = node_map.get(node_id)
            if not node:
                return
            node_type = node.get("type", "agent")
            node_config = node.get("config", {})
            try:
                if node_type == "agent":
                    result = await self.orchestrator.execute_task(
                        agent_id=node_config.get("agent_id", ""),
                        task=node_config.get("task", ""),
                        context=input_data,
                    )
                    results[node_id] = result
                elif node_type == "tool":
                    from app.tools.registry import ToolRegistry
                    result = await ToolRegistry.execute(
                        node_config.get("tool", ""),
                        {**input_data, **node_config.get("params", {})},
                    )
                    results[node_id] = {"output": result.output}
                else:
                    results[node_id] = {"output": None}
            except Exception as e:
                results[node_id] = {"error": str(e)}
            completed_nodes.add(node_id)

        await asyncio.gather(*[execute_node(nid) for nid in entry_nodes])

        return {
            "status": "completed",
            "results": results,
        }
