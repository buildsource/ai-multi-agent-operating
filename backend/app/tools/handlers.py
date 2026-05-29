import asyncio
import json
import time
from datetime import datetime
from typing import Any
from httpx import AsyncClient
from app.core.logging import get_logger

logger = get_logger("tool_handlers")


async def handle_web_search(query: str, num_results: int = 5) -> list[dict[str, Any]]:
    try:
        async with AsyncClient(timeout=15) as client:
            response = await client.get(
                "https://api.duckduckgo.com",
                params={"q": query, "format": "json"},
            )
            data = response.json()
            results = []
            for topic in data.get("RelatedTopics", [])[:num_results]:
                if "Text" in topic:
                    results.append({"title": topic.get("Text", ""), "url": topic.get("FirstURL", "")})
            return results
    except Exception as e:
        logger.error("web_search_failed", error=str(e))
        return [{"error": str(e)}]


async def handle_read_file(filepath: str) -> str:
    try:
        import aiofiles
        async with aiofiles.open(filepath, "r", encoding="utf-8") as f:
            return await f.read()
    except Exception as e:
        return f"Error reading file: {e}"


async def handle_execute_code(code: str, timeout: int = 10) -> dict[str, Any]:
    import sys, io, contextlib
    output = io.StringIO()
    error = io.StringIO()
    try:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            exec_globals = {"__builtins__": __builtins__}
            exec(code, exec_globals)
        return {"stdout": output.getvalue(), "stderr": error.getvalue(), "success": True}
    except Exception as e:
        return {"stdout": output.getvalue(), "stderr": str(e), "success": False}


async def handle_get_current_time(timezone: str = "UTC") -> dict[str, str]:
    now = datetime.now()
    return {
        "utc_time": now.isoformat(),
        "timestamp": now.timestamp(),
        "timezone": timezone,
        "formatted": now.strftime("%Y-%m-%d %H:%M:%S"),
    }


async def handle_http_request(
    url: str,
    method: str = "GET",
    headers: dict[str, Any] = None,
    body: dict[str, Any] = None,
) -> dict[str, Any]:
    async with AsyncClient(timeout=30) as client:
        response = await client.request(
            method=method,
            url=url,
            headers=headers or {},
            json=body or {},
        )
        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "body": response.text[:10000],
        }


async def handle_send_webhook(
    url: str,
    payload: dict[str, Any] = None,
    method: str = "POST",
) -> dict[str, Any]:
    return await handle_http_request(url, method=method, body=payload)


HANDLER_MAP = {
    "web_search": handle_web_search,
    "read_file": handle_read_file,
    "execute_code": handle_execute_code,
    "get_current_time": handle_get_current_time,
    "http_request": handle_http_request,
    "send_webhook": handle_send_webhook,
}


def get_handler(name: str):
    return HANDLER_MAP.get(name)
