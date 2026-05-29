from __future__ import annotations
import asyncio
import time
import inspect
from typing import Any, Callable, Optional
from pydantic import BaseModel, Field

from app.database.models import Tool
from app.core.logging import get_logger

logger = get_logger("tool_registry")


class ToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: dict[str, Any]
    handler: Optional[Callable] = None
    timeout: int = 30
    retry_count: int = 2
    is_system: bool = False
    category: str = "general"


class ToolResult(BaseModel):
    success: bool
    output: Any = None
    error: Optional[str] = None
    duration_ms: int = 0


class ToolRegistry:
    _tools: dict[str, ToolDefinition] = {}

    @classmethod
    def register(cls, definition: ToolDefinition) -> None:
        cls._tools[definition.name] = definition
        logger.info("tool_registered", name=definition.name, category=definition.category)

    @classmethod
    def unregister(cls, name: str) -> None:
        cls._tools.pop(name, None)

    @classmethod
    def get(cls, name: str) -> Optional[ToolDefinition]:
        return cls._tools.get(name)

    @classmethod
    def list(cls, category: Optional[str] = None) -> list[ToolDefinition]:
        if category:
            return [t for t in cls._tools.values() if t.category == category]
        return list(cls._tools.values())

    @classmethod
    def get_openai_tools(cls) -> list[dict[str, Any]]:
        tools = []
        for t in cls._tools.values():
            tools.append({
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.input_schema,
                },
            })
        return tools

    @classmethod
    async def execute(cls, name: str, params: dict[str, Any]) -> ToolResult:
        tool = cls._tools.get(name)
        if not tool:
            return ToolResult(success=False, error=f"Tool {name} not found")

        start_time = time.time()
        last_error = None

        for attempt in range(tool.retry_count + 1):
            try:
                if tool.handler:
                    if inspect.iscoroutinefunction(tool.handler):
                        result = await asyncio.wait_for(
                            tool.handler(**params),
                            timeout=tool.timeout,
                        )
                    else:
                        result = await asyncio.wait_for(
                            asyncio.to_thread(tool.handler, **params),
                            timeout=tool.timeout,
                        )
                    duration = int((time.time() - start_time) * 1000)
                    return ToolResult(success=True, output=result, duration_ms=duration)
                return ToolResult(success=False, error="No handler registered")
            except asyncio.TimeoutError:
                last_error = f"Tool execution timed out after {tool.timeout}s"
                logger.warning("tool_timeout", name=name, attempt=attempt + 1)
            except Exception as e:
                last_error = str(e)
                logger.warning("tool_error", name=name, attempt=attempt + 1, error=str(e))
                if attempt < tool.retry_count:
                    await asyncio.sleep(1 * (attempt + 1))

        duration = int((time.time() - start_time) * 1000)
        return ToolResult(success=False, error=last_error, duration_ms=duration)

    @classmethod
    async def execute_from_db(cls, tool: Tool, params: dict[str, Any]) -> ToolResult:
        if tool.name not in cls._tools:
            return ToolResult(success=False, error=f"Tool {tool.name} not registered in runtime")
        return await cls.execute(tool.name, params)


def tool(
    name: str,
    description: str,
    input_schema: dict[str, Any],
    category: str = "general",
    timeout: int = 30,
    retry_count: int = 2,
):
    def decorator(func: Callable) -> Callable:
        ToolRegistry.register(ToolDefinition(
            name=name,
            description=description,
            input_schema=input_schema,
            handler=func,
            timeout=timeout,
            retry_count=retry_count,
            category=category,
        ))
        return func
    return decorator
