import asyncio
import json
from typing import Any, Callable, Optional
from datetime import datetime
from enum import Enum

from app.core.deps import redis_client
from app.core.logging import get_logger

logger = get_logger("task_queue")


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaskQueue:
    def __init__(self, queue_name: str = "default"):
        self.queue_name = queue_name
        self._handlers: dict[str, Callable] = {}
        self._running = False

    def register_handler(self, task_type: str, handler: Callable) -> None:
        self._handlers[task_type] = handler
        logger.info("handler_registered", task_type=task_type, queue=self.queue_name)

    async def enqueue(
        self,
        task_type: str,
        payload: dict[str, Any],
        priority: TaskPriority = TaskPriority.MEDIUM,
        delay_seconds: int = 0,
    ) -> str:
        import uuid
        task_id = str(uuid.uuid4())
        task = {
            "id": task_id,
            "type": task_type,
            "payload": payload,
            "priority": priority.value,
            "created_at": datetime.now().isoformat(),
            "scheduled_at": None,
        }
        if delay_seconds > 0:
            from datetime import timedelta
            task["scheduled_at"] = (datetime.now() + timedelta(seconds=delay_seconds)).isoformat()

        try:
            await redis_client.lpush(
                f"queue:{self.queue_name}",
                json.dumps(task),
            )
            logger.info("task_enqueued", task_id=task_id, task_type=task_type)
        except Exception as e:
            logger.error("task_enqueue_failed", error=str(e))
        return task_id

    async def process_next(self) -> bool:
        try:
            task_data = await redis_client.rpop(f"queue:{self.queue_name}")
            if not task_data:
                return False
            task = json.loads(task_data)
            handler = self._handlers.get(task["type"])
            if not handler:
                logger.warning("no_handler_for_task", task_type=task["type"])
                return False
            if asyncio.iscoroutinefunction(handler):
                await handler(task["payload"])
            else:
                handler(task["payload"])
            return True
        except Exception as e:
            logger.error("task_processing_failed", error=str(e))
            return False

    async def start_worker(self, poll_interval: float = 0.5) -> None:
        self._running = True
        logger.info("worker_started", queue=self.queue_name, poll_interval=poll_interval)
        while self._running:
            processed = await self.process_next()
            if not processed:
                await asyncio.sleep(poll_interval)

    async def stop_worker(self) -> None:
        self._running = False
        logger.info("worker_stopped", queue=self.queue_name)

    async def get_queue_length(self) -> int:
        try:
            return await redis_client.llen(f"queue:{self.queue_name}")
        except Exception:
            return 0

    async def clear_queue(self) -> None:
        try:
            await redis_client.delete(f"queue:{self.queue_name}")
        except Exception:
            pass
