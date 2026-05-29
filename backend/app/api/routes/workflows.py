from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.database.models import Workflow, WorkflowStatus

router = APIRouter()


class WorkflowCreate(BaseModel):
    name: str
    description: str | None = None
    definition: dict[str, Any] | None = None
    config: dict[str, Any] | None = None


class WorkflowNode(BaseModel):
    id: str
    type: str
    label: str
    config: dict[str, Any]
    position: dict[str, float]


class WorkflowEdge(BaseModel):
    id: str
    source: str
    target: str
    label: str | None = None


class WorkflowDefinition(BaseModel):
    nodes: list[WorkflowNode]
    edges: list[WorkflowEdge]


class WorkflowResponse(BaseModel):
    id: str
    name: str
    description: str | None
    status: str
    definition: dict[str, Any] | None
    config: dict[str, Any] | None
    version: str
    created_at: str
    updated_at: str


class WorkflowUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: WorkflowStatus | None = None
    definition: dict[str, Any] | None = None
    config: dict[str, Any] | None = None


@router.get("", response_model=list[WorkflowResponse])
async def list_workflows(
    status: WorkflowStatus | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    query = select(Workflow).where(Workflow.user_id == current_user["sub"])
    if status:
        query = query.where(Workflow.status == status)
    query = query.offset(skip).limit(limit).order_by(Workflow.updated_at.desc())
    result = await db.execute(query)
    workflows = result.scalars().all()
    return [
        WorkflowResponse(
            id=w.id, name=w.name, description=w.description,
            status=w.status.value, definition=w.definition,
            config=w.config, version=w.version,
            created_at=w.created_at.isoformat(),
            updated_at=w.updated_at.isoformat(),
        )
        for w in workflows
    ]


@router.post("", response_model=WorkflowResponse, status_code=201)
async def create_workflow(
    request: WorkflowCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    workflow = Workflow(
        name=request.name,
        description=request.description,
        definition=request.definition or {"nodes": [], "edges": []},
        config=request.config or {},
        user_id=current_user["sub"],
    )
    db.add(workflow)
    await db.flush()
    await db.refresh(workflow)
    return WorkflowResponse(
        id=workflow.id, name=workflow.name,
        description=workflow.description,
        status=workflow.status.value, definition=workflow.definition,
        config=workflow.config, version=workflow.version,
        created_at=workflow.created_at.isoformat(),
        updated_at=workflow.updated_at.isoformat(),
    )


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(
        select(Workflow).where(
            Workflow.id == workflow_id,
            Workflow.user_id == current_user["sub"],
        )
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return WorkflowResponse(
        id=workflow.id, name=workflow.name,
        description=workflow.description,
        status=workflow.status.value, definition=workflow.definition,
        config=workflow.config, version=workflow.version,
        created_at=workflow.created_at.isoformat(),
        updated_at=workflow.updated_at.isoformat(),
    )


@router.put("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: str,
    request: WorkflowUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(
        select(Workflow).where(
            Workflow.id == workflow_id,
            Workflow.user_id == current_user["sub"],
        )
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    update_data = request.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workflow, field, value)
    await db.flush()
    await db.refresh(workflow)
    return WorkflowResponse(
        id=workflow.id, name=workflow.name,
        description=workflow.description,
        status=workflow.status.value, definition=workflow.definition,
        config=workflow.config, version=workflow.version,
        created_at=workflow.created_at.isoformat(),
        updated_at=workflow.updated_at.isoformat(),
    )


@router.delete("/{workflow_id}", status_code=204)
async def delete_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(
        select(Workflow).where(
            Workflow.id == workflow_id,
            Workflow.user_id == current_user["sub"],
        )
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    await db.delete(workflow)
