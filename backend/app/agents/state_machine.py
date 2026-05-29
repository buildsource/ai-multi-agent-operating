from enum import Enum
from typing import Any, Optional
from datetime import datetime
import asyncio


class AgentState(str, Enum):
    INITIALIZING = "initializing"
    IDLE = "idle"
    RUNNING = "running"
    WAITING = "waiting"
    PAUSED = "paused"
    ERROR = "error"
    RECOVERING = "recovering"
    TERMINATED = "terminated"


class StateTransitionError(Exception):
    pass


class AgentStateMachine:
    VALID_TRANSITIONS = {
        AgentState.INITIALIZING: [AgentState.IDLE, AgentState.ERROR],
        AgentState.IDLE: [AgentState.RUNNING, AgentState.TERMINATED],
        AgentState.RUNNING: [AgentState.IDLE, AgentState.WAITING, AgentState.PAUSED, AgentState.ERROR],
        AgentState.WAITING: [AgentState.RUNNING, AgentState.PAUSED, AgentState.ERROR],
        AgentState.PAUSED: [AgentState.RUNNING, AgentState.IDLE, AgentState.TERMINATED],
        AgentState.ERROR: [AgentState.RECOVERING, AgentState.TERMINATED],
        AgentState.RECOVERING: [AgentState.IDLE, AgentState.ERROR],
        AgentState.TERMINATED: [],
    }

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self._state: AgentState = AgentState.INITIALIZING
        self._previous_state: Optional[AgentState] = None
        self._state_changed_at: datetime = datetime.now()
        self._error_count: int = 0
        self._max_retries: int = 3
        self._lock = asyncio.Lock()

    @property
    def state(self) -> AgentState:
        return self._state

    async def transition_to(self, new_state: AgentState) -> None:
        async with self._lock:
            if new_state not in self.VALID_TRANSITIONS.get(self._state, []):
                raise StateTransitionError(
                    f"Cannot transition from {self._state.value} to {new_state.value}"
                )
            self._previous_state = self._state
            self._state = new_state
            self._state_changed_at = datetime.now()
            if new_state == AgentState.ERROR:
                self._error_count += 1

    async def pause(self) -> None:
        if self._state == AgentState.RUNNING:
            await self.transition_to(AgentState.PAUSED)

    async def resume(self) -> None:
        if self._state == AgentState.PAUSED:
            await self.transition_to(AgentState.RUNNING)

    async def fail(self) -> None:
        await self.transition_to(AgentState.ERROR)

    async def recover(self) -> bool:
        if self._error_count < self._max_retries:
            await self.transition_to(AgentState.RECOVERING)
            await asyncio.sleep(1)
            await self.transition_to(AgentState.IDLE)
            return True
        await self.transition_to(AgentState.TERMINATED)
        return False

    def get_state_info(self) -> dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "current_state": self._state.value,
            "previous_state": self._previous_state.value if self._previous_state else None,
            "state_changed_at": self._state_changed_at.isoformat(),
            "error_count": self._error_count,
            "max_retries": self._max_retries,
        }
