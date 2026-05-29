from typing import Any, Optional
from pydantic import BaseModel, Field


class WorkflowNode(BaseModel):
    id: str
    type: str = Field(..., pattern="^(agent|tool|condition|trigger|input|output)$")
    label: str
    config: dict[str, Any] = Field(default_factory=dict)
    position: dict[str, float] = Field(default_factory=lambda: {"x": 0, "y": 0})


class WorkflowEdge(BaseModel):
    id: str
    source: str
    target: str
    label: Optional[str] = None
    condition: Optional[str] = None


class WorkflowDefinition(BaseModel):
    nodes: list[WorkflowNode] = Field(default_factory=list)
    edges: list[WorkflowEdge] = Field(default_factory=list)


class WorkflowBuilder:
    def __init__(self):
        self.definition = WorkflowDefinition()

    def add_node(
        self,
        node_id: str,
        node_type: str,
        label: str,
        config: Optional[dict[str, Any]] = None,
        position: Optional[dict[str, float]] = None,
    ) -> "WorkflowBuilder":
        self.definition.nodes.append(
            WorkflowNode(
                id=node_id,
                type=node_type,
                label=label,
                config=config or {},
                position=position or {"x": 0, "y": 0},
            )
        )
        return self

    def add_edge(
        self,
        edge_id: str,
        source: str,
        target: str,
        label: Optional[str] = None,
        condition: Optional[str] = None,
    ) -> "WorkflowBuilder":
        self.definition.edges.append(
            WorkflowEdge(
                id=edge_id,
                source=source,
                target=target,
                label=label,
                condition=condition,
            )
        )
        return self

    def add_agent_node(
        self,
        node_id: str,
        agent_id: str,
        task: str,
        label: Optional[str] = None,
    ) -> "WorkflowBuilder":
        return self.add_node(
            node_id=node_id,
            node_type="agent",
            label=label or f"Agent: {agent_id[:8]}",
            config={"agent_id": agent_id, "task": task},
        )

    def add_tool_node(
        self,
        node_id: str,
        tool_name: str,
        params: Optional[dict[str, Any]] = None,
        label: Optional[str] = None,
    ) -> "WorkflowBuilder":
        return self.add_node(
            node_id=node_id,
            node_type="tool",
            label=label or f"Tool: {tool_name}",
            config={"tool": tool_name, "params": params or {}},
        )

    def add_condition_node(
        self,
        node_id: str,
        condition: str,
        label: Optional[str] = None,
    ) -> "WorkflowBuilder":
        return self.add_node(
            node_id=node_id,
            node_type="condition",
            label=label or "Condition",
            config={"condition": condition},
        )

    def add_trigger_node(
        self,
        node_id: str,
        trigger_type: str = "manual",
        config: Optional[dict[str, Any]] = None,
    ) -> "WorkflowBuilder":
        return self.add_node(
            node_id=node_id,
            node_type="trigger",
            label=f"Trigger: {trigger_type}",
            config={"trigger_type": trigger_type, **(config or {})},
        )

    def build(self) -> dict[str, Any]:
        return self.definition.model_dump()

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "WorkflowBuilder":
        builder = WorkflowBuilder()
        builder.definition = WorkflowDefinition(**data)
        return builder
