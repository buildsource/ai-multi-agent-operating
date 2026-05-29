from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.database.models import Agent, AgentStatus, AgentType
from app.orchestrator.orchestrator import AgentOrchestrator
from app.agents.registry import AgentRegistry

router = APIRouter()


class AgentCreate(BaseModel):
    name: str
    type: AgentType = AgentType.CUSTOM
    description: str | None = None
    system_prompt: str | None = None
    model: str = "qwen3:latest"
    temperature: float = 0.7
    max_tokens: int = 4096
    config: dict[str, Any] | None = None


class AgentResponse(BaseModel):
    id: str
    name: str
    type: str
    description: str | None
    status: str
    model: str
    temperature: float
    max_tokens: int
    is_active: bool
    created_at: str
    config: dict[str, Any] | None


class AgentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    system_prompt: str | None = None
    model: str | None = None
    temperature: float | None = None
    max_tokens: int | None = None
    status: AgentStatus | None = None
    config: dict[str, Any] | None = None


class AgentTaskRequest(BaseModel):
    task: str
    session_id: str | None = None
    context: dict[str, Any] | None = None


@router.get("", response_model=list[AgentResponse])
async def list_agents(
    type: AgentType | None = None,
    status: AgentStatus | None = None,
    is_active: bool | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    query = select(Agent)
    if type:
        query = query.where(Agent.type == type)
    if status:
        query = query.where(Agent.status == status)
    if is_active is not None:
        query = query.where(Agent.is_active == is_active)
    query = query.offset(skip).limit(limit).order_by(Agent.created_at.desc())
    result = await db.execute(query)
    agents = result.scalars().all()
    return [
        AgentResponse(
            id=a.id, name=a.name, type=a.type.value, description=a.description,
            status=a.status.value, model=a.model, temperature=a.temperature,
            max_tokens=a.max_tokens, is_active=a.is_active,
            created_at=a.created_at.isoformat(), config=a.config,
        )
        for a in agents
    ]


@router.post("", response_model=AgentResponse, status_code=201)
async def create_agent(
    request: AgentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    agent = Agent(
        name=request.name,
        type=request.type,
        description=request.description,
        system_prompt=request.system_prompt,
        model=request.model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
        config=request.config or {},
        user_id=current_user["sub"],
    )
    db.add(agent)
    await db.flush()
    await db.refresh(agent)
    await AgentRegistry.register(agent)
    return AgentResponse(
        id=agent.id, name=agent.name, type=agent.type.value,
        description=agent.description, status=agent.status.value,
        model=agent.model, temperature=agent.temperature,
        max_tokens=agent.max_tokens, is_active=agent.is_active,
        created_at=agent.created_at.isoformat(), config=agent.config,
    )


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return AgentResponse(
        id=agent.id, name=agent.name, type=agent.type.value,
        description=agent.description, status=agent.status.value,
        model=agent.model, temperature=agent.temperature,
        max_tokens=agent.max_tokens, is_active=agent.is_active,
        created_at=agent.created_at.isoformat(), config=agent.config,
    )


@router.put("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str,
    request: AgentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    update_data = request.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)
    await db.flush()
    await db.refresh(agent)
    if agent.status == AgentStatus.TERMINATED:
        await AgentRegistry.unregister(agent.id)
    return AgentResponse(
        id=agent.id, name=agent.name, type=agent.type.value,
        description=agent.description, status=agent.status.value,
        model=agent.model, temperature=agent.temperature,
        max_tokens=agent.max_tokens, is_active=agent.is_active,
        created_at=agent.created_at.isoformat(), config=agent.config,
    )


@router.delete("/{agent_id}", status_code=204)
async def delete_agent(
    agent_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    await AgentRegistry.unregister(agent_id)
    await db.delete(agent)


@router.post("/{agent_id}/execute")
async def execute_agent_task(
    agent_id: str,
    request: AgentTaskRequest,
    current_user: dict[str, Any] = Depends(get_current_user),
):
    orchestrator = AgentOrchestrator()
    result = await orchestrator.execute_task(
        agent_id=agent_id,
        task=request.task,
        session_id=request.session_id,
        context=request.context,
    )
    return result
