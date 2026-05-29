from __future__ import annotations
from typing import Any, Optional
from app.agents.base import BaseAgent
from app.database.models import Agent


class AgentRegistry:
    _agents: dict[str, BaseAgent] = {}

    @classmethod
    async def register(cls, agent: Agent) -> None:
        from app.agents.specialized import create_specialized_agent
        instance = create_specialized_agent(agent)
        cls._agents[agent.id] = instance

    @classmethod
    async def unregister(cls, agent_id: str) -> None:
        cls._agents.pop(agent_id, None)

    @classmethod
    def get(cls, agent_id: str) -> Optional[BaseAgent]:
        return cls._agents.get(agent_id)

    @classmethod
    def list(cls) -> list[BaseAgent]:
        return list(cls._agents.values())

    @classmethod
    async def register_from_db(cls, agent: Agent) -> None:
        await cls.register(agent)

    @classmethod
    async def load_all(cls, agents: list[Agent]) -> None:
        for agent in agents:
            if agent.is_active:
                await cls.register(agent)
