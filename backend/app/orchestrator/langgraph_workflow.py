from typing import Any, Optional, TypedDict, Literal
from langgraph.graph import StateGraph, END
from app.agents.registry import AgentRegistry
from app.agents.base import AgentContext
from app.memory.manager import MemoryManager


class AgentState(TypedDict):
    task: str
    session_id: Optional[str]
    context: dict[str, Any]
    current_step: str
    results: list[dict[str, Any]]
    errors: list[str]
    completed: bool


async def analyze_task(state: AgentState) -> AgentState:
    agent = AgentRegistry.get("orchestrator")
    if not agent:
        state["errors"].append("Orchestrator agent not available")
        state["completed"] = True
        return state
    result = await agent.execute(
        AgentContext(
            agent_id="orchestrator",
            task=f"Analyze and decompose: {state['task']}",
            session_id=state.get("session_id"),
            context=state.get("context"),
        )
    )
    state["results"].append({"step": "analysis", "content": result.content})
    state["current_step"] = "execute"
    return state


async def execute_subtasks(state: AgentState) -> AgentState:
    import json, asyncio
    agents = AgentRegistry.list()
    if not agents:
        state["errors"].append("No agents available")
        state["completed"] = True
        return state

    tasks = []
    for agent in agents[:3]:
        tasks.append(
            agent.execute(
                AgentContext(
                    agent_id=agent.agent_id,
                    task=state["task"],
                    session_id=state.get("session_id"),
                    context=state.get("context"),
                )
            )
        )

    results = await asyncio.gather(*tasks, return_exceptions=True)
    for i, r in enumerate(results):
        if isinstance(r, dict):
            state["results"].append({"step": f"agent_{i}", "content": r.get("content", "")})
        else:
            state["errors"].append(str(r))

    state["current_step"] = "synthesize"
    return state


async def synthesize_results(state: AgentState) -> AgentState:
    agent = AgentRegistry.get("orchestrator")
    if not agent:
        state["completed"] = True
        return state

    combined = "\n\n".join([r.get("content", "") for r in state["results"]])
    result = await agent.execute(
        AgentContext(
            agent_id="orchestrator",
            task=f"Synthesize these results into a coherent response:\n\n{combined}",
            session_id=state.get("session_id"),
            context=state.get("context"),
        )
    )
    state["results"].append({"step": "synthesis", "content": result.content})
    state["completed"] = True
    return state


def should_continue(state: AgentState) -> Literal["execute_subtasks", "synthesize_results", "__end__"]:
    if state["completed"]:
        return "__end__"
    if state["current_step"] == "execute":
        return "execute_subtasks"
    return "synthesize_results"


def create_langgraph_workflow() -> StateGraph:
    workflow = StateGraph(AgentState)
    workflow.add_node("analyze_task", analyze_task)
    workflow.add_node("execute_subtasks", execute_subtasks)
    workflow.add_node("synthesize_results", synthesize_results)
    workflow.set_entry_point("analyze_task")
    workflow.add_conditional_edges(
        "analyze_task",
        should_continue,
        {"execute_subtasks": "execute_subtasks", "synthesize_results": "synthesize_results", "__end__": END},
    )
    workflow.add_conditional_edges(
        "execute_subtasks",
        should_continue,
        {"synthesize_results": "synthesize_results", "__end__": END},
    )
    workflow.add_conditional_edges(
        "synthesize_results",
        should_continue,
        {"__end__": END},
    )
    return workflow.compile()
