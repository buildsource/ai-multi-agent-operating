from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.database.models import Tool, ToolStatus

router = APIRouter()


class ToolCreate(BaseModel):
    name: str
    description: str
    schema: dict[str, Any]
    category: str = "general"
    handler_type: str = "python"
    handler_config: dict[str, Any] | None = None
    timeout: int = 30
    retry_count: int = 2


class ToolResponse(BaseModel):
    id: str
    name: str
    description: str
    schema: dict[str, Any]
    category: str
    status: str
    handler_type: str
    timeout: int
    retry_count: int
    is_system: bool
    created_at: str


class ToolUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    schema: dict[str, Any] | None = None
    category: str | None = None
    status: ToolStatus | None = None
    handler_type: str | None = None
    handler_config: dict[str, Any] | None = None
    timeout: int | None = None
    retry_count: int | None = None


class ToolExecuteRequest(BaseModel):
    params: dict[str, Any]


@router.get("", response_model=list[ToolResponse])
async def list_tools(
    category: str | None = None,
    status: ToolStatus | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    query = select(Tool)
    if category:
        query = query.where(Tool.category == category)
    if status:
        query = query.where(Tool.status == status)
    query = query.offset(skip).limit(limit).order_by(Tool.name)
    result = await db.execute(query)
    tools = result.scalars().all()
    return [
        ToolResponse(
            id=t.id, name=t.name, description=t.description,
            schema=t.schema, category=t.category, status=t.status.value,
            handler_type=t.handler_type, timeout=t.timeout,
            retry_count=t.retry_count, is_system=t.is_system,
            created_at=t.created_at.isoformat(),
        )
        for t in tools
    ]


@router.post("", response_model=ToolResponse, status_code=201)
async def create_tool(
    request: ToolCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    tool = Tool(
        name=request.name,
        description=request.description,
        schema=request.schema,
        category=request.category,
        handler_type=request.handler_type,
        handler_config=request.handler_config or {},
        timeout=request.timeout,
        retry_count=request.retry_count,
    )
    db.add(tool)
    await db.flush()
    await db.refresh(tool)
    return ToolResponse(
        id=tool.id, name=tool.name, description=tool.description,
        schema=tool.schema, category=tool.category,
        status=tool.status.value, handler_type=tool.handler_type,
        timeout=tool.timeout, retry_count=tool.retry_count,
        is_system=tool.is_system,
        created_at=tool.created_at.isoformat(),
    )


@router.get("/{tool_id}", response_model=ToolResponse)
async def get_tool(
    tool_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(select(Tool).where(Tool.id == tool_id))
    tool = result.scalar_one_or_none()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    return ToolResponse(
        id=tool.id, name=tool.name, description=tool.description,
        schema=tool.schema, category=tool.category,
        status=tool.status.value, handler_type=tool.handler_type,
        timeout=tool.timeout, retry_count=tool.retry_count,
        is_system=tool.is_system,
        created_at=tool.created_at.isoformat(),
    )


@router.put("/{tool_id}", response_model=ToolResponse)
async def update_tool(
    tool_id: str,
    request: ToolUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(select(Tool).where(Tool.id == tool_id))
    tool = result.scalar_one_or_none()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    update_data = request.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(tool, field, value)
    await db.flush()
    await db.refresh(tool)
    return ToolResponse(
        id=tool.id, name=tool.name, description=tool.description,
        schema=tool.schema, category=tool.category,
        status=tool.status.value, handler_type=tool.handler_type,
        timeout=tool.timeout, retry_count=tool.retry_count,
        is_system=tool.is_system,
        created_at=tool.created_at.isoformat(),
    )


@router.delete("/{tool_id}", status_code=204)
async def delete_tool(
    tool_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(select(Tool).where(Tool.id == tool_id))
    tool = result.scalar_one_or_none()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    await db.delete(tool)
