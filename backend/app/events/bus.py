import asyncio
import json
from typing import Any, Callable, Optional
from datetime import datetime

from app.core.logging import get_logger
from app.core.deps import redis_client

logger = get_logger("event_bus")


class EventBus:
    _subscribers: dict[str, list[Callable]] = {}
    _redis_enabled: bool = False

    @classmethod
    async def initialize(cls) -> None:
        try:
            await redis_client.ping()
            cls._redis_enabled = True
            logger.info("event_bus_redis_connected")
        except Exception as e:
            logger.warning("event_bus_redis_unavailable", error=str(e))

    @classmethod
    async def publish(
        cls,
        event_type: str,
        source: str,
        data: Optional[dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
    ) -> None:
        event = {
            "event_type": event_type,
            "source": source,
            "data": data or {},
            "correlation_id": correlation_id,
            "timestamp": datetime.now().isoformat(),
        }
        if cls._redis_enabled:
            try:
                await redis_client.publish(
                    "events",
                    json.dumps(event),
                )
            except Exception as e:
                logger.warning("redis_publish_failed", error=str(e))
        subscribers = cls._subscribers.get(event_type, [])
        for callback in subscribers:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(event)
                else:
                    callback(event)
            except Exception as e:
                logger.error("event_callback_failed", event_type=event_type, error=str(e))

    @classmethod
    def subscribe(cls, event_type: str, callback: Callable) -> None:
        if event_type not in cls._subscribers:
            cls._subscribers[event_type] = []
        cls._subscribers[event_type].append(callback)
        logger.info("subscriber_added", event_type=event_type)

    @classmethod
    def unsubscribe(cls, event_type: str, callback: Callable) -> None:
        if event_type in cls._subscribers:
            cls._subscribers[event_type] = [
                cb for cb in cls._subscribers[event_type] if cb != callback
            ]

    @classmethod
    async def get_redis_streams(cls) -> list[dict[str, Any]]:
        if not cls._redis_enabled:
            return []
        try:
            events = await redis_client.xread({"events": "0"}, count=100)
            return events
        except Exception as e:
            logger.error("redis_stream_read_failed", error=str(e))
            return []
