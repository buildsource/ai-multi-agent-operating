from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator, Optional
from pydantic import BaseModel, Field


class AgentContext(BaseModel):
    agent_id: str
    session_id: Optional[str] = None
    task: str
    context: dict[str, Any] = Field(default_factory=dict)
    memory: list[dict[str, Any]] = Field(default_factory=list)
    tools_available: list[dict[str, Any]] = Field(default_factory=list)


class AgentResult(BaseModel):
    agent_id: str
    content: str
    reasoning: Optional[str] = None
    tools_used: list[dict[str, Any]] = Field(default_factory=list)
    tokens_used: int = 0
    latency_ms: int = 0
    model_used: str = ""
    confidence_score: float = 0.0
    metadata: dict[str, Any] = Field(default_factory=dict)


class BaseAgent(ABC):
    def __init__(self, agent_id: str, name: str, model: str = "qwen3:latest", temperature: float = 0.7, max_tokens: int = 4096, system_prompt: Optional[str] = None):
        self.agent_id = agent_id
        self.name = name
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.system_prompt = system_prompt or self._default_system_prompt()

    @abstractmethod
    def _default_system_prompt(self) -> str:
        ...

    @abstractmethod
    async def execute(self, context: AgentContext) -> AgentResult:
        ...

    @abstractmethod
    async def stream_execute(self, context: AgentContext) -> AsyncGenerator[str, Any]:
        ...

    async def get_tools(self) -> list[dict[str, Any]]:
        return []

    async def get_state(self) -> dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
