from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from app.websocket.manager import ws_manager
from app.core.security import decode_token
from app.core.logging import get_logger

logger = get_logger("ws_routes")
router = APIRouter()


@router.websocket("/ws/{channel}")
async def websocket_endpoint(
    websocket: WebSocket,
    channel: str = "global",
    token: str = Query(""),
):
    user_id = None
    if token:
        try:
            payload = decode_token(token)
            user_id = payload.get("sub")
        except Exception:
            pass

    await ws_manager.connect(websocket, channel, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            logger.debug("ws_message_received", channel=channel, data=data[:100])
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket, channel, user_id)
    except Exception as e:
        logger.error("ws_error", channel=channel, error=str(e))
        await ws_manager.disconnect(websocket, channel, user_id)


@router.websocket("/ws/agent/{agent_id}")
async def agent_websocket(
    websocket: WebSocket,
    agent_id: str,
    token: str = Query(""),
):
    user_id = None
    if token:
        try:
            payload = decode_token(token)
            user_id = payload.get("sub")
        except Exception:
            pass
    await ws_manager.connect(websocket, f"agent:{agent_id}", user_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket, f"agent:{agent_id}", user_id)
