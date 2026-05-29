import asyncio
import json
from typing import Any, Optional, Callable
from fastapi import WebSocket
from app.core.logging import get_logger

logger = get_logger("ws_manager")


class WebSocketManager:
    def __init__(self):
        self._connections: dict[str, set[WebSocket]] = {}
        self._user_connections: dict[str, set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, channel: str = "global", user_id: Optional[str] = None) -> None:
        await websocket.accept()
        if channel not in self._connections:
            self._connections[channel] = set()
        self._connections[channel].add(websocket)
        if user_id:
            if user_id not in self._user_connections:
                self._user_connections[user_id] = set()
            self._user_connections[user_id].add(websocket)
        logger.info("ws_client_connected", channel=channel, user_id=user_id)

    async def disconnect(self, websocket: WebSocket, channel: str = "global", user_id: Optional[str] = None) -> None:
        if channel in self._connections:
            self._connections[channel].discard(websocket)
        if user_id and user_id in self._user_connections:
            self._user_connections[user_id].discard(websocket)
        logger.info("ws_client_disconnected", channel=channel)

    async def broadcast(self, channel: str, message: dict[str, Any]) -> None:
        if channel not in self._connections:
            return
        payload = json.dumps(message, default=str)
        dead_connections = set()
        for ws in self._connections[channel]:
            try:
                await ws.send_text(payload)
            except Exception:
                dead_connections.add(ws)
        for ws in dead_connections:
            self._connections[channel].discard(ws)

    async def send_to_user(self, user_id: str, message: dict[str, Any]) -> None:
        if user_id not in self._user_connections:
            return
        payload = json.dumps(message, default=str)
        dead_connections = set()
        for ws in self._user_connections[user_id]:
            try:
                await ws.send_text(payload)
            except Exception:
                dead_connections.add(ws)
        for ws in dead_connections:
            self._user_connections[user_id].discard(ws)

    async def broadcast_agent_status(self, agent_id: str, status: str, data: Optional[dict[str, Any]] = None) -> None:
        await self.broadcast("agents", {
            "type": "agent_status",
            "agent_id": agent_id,
            "status": status,
            "data": data or {},
            "timestamp": __import__("datetime").datetime.now().isoformat(),
        })

    async def broadcast_workflow_progress(self, workflow_id: str, status: str, progress: float, data: Optional[dict[str, Any]] = None) -> None:
        await self.broadcast("workflows", {
            "type": "workflow_progress",
            "workflow_id": workflow_id,
            "status": status,
            "progress": progress,
            "data": data or {},
            "timestamp": __import__("datetime").datetime.now().isoformat(),
        })

    async def broadcast_log(self, level: str, message: str, source: Optional[str] = None) -> None:
        await self.broadcast("logs", {
            "type": "log",
            "level": level,
            "message": message,
            "source": source,
            "timestamp": __import__("datetime").datetime.now().isoformat(),
        })

    async def broadcast_execution_result(self, execution_id: str, result: dict[str, Any]) -> None:
        await self.broadcast("executions", {
            "type": "execution_result",
            "execution_id": execution_id,
            "result": result,
            "timestamp": __import__("datetime").datetime.now().isoformat(),
        })

    def get_connection_count(self, channel: str = "global") -> int:
        return len(self._connections.get(channel, set()))


ws_manager = WebSocketManager()
