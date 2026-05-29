from typing import Any, AsyncGenerator, Optional
from app.agents.base import BaseAgent, AgentContext, AgentResult
from app.database.models import Agent, AgentType


def create_specialized_agent(agent_model: Agent) -> BaseAgent:
    mapping = {
        AgentType.CTO: CTOAgent,
        AgentType.RESEARCH: ResearchAgent,
        AgentType.SUPPORT: SupportAgent,
        AgentType.WORKFLOW: WorkflowAgent,
        AgentType.MEMORY: MemoryAgent,
        AgentType.CUSTOM: CustomAgent,
    }
    agent_class = mapping.get(agent_model.type, CustomAgent)
    return agent_class(
        agent_id=agent_model.id,
        name=agent_model.name,
        model=agent_model.model,
        temperature=agent_model.temperature,
        max_tokens=agent_model.max_tokens,
        system_prompt=agent_model.system_prompt,
    )


class CTOAgent(BaseAgent):
    def _default_system_prompt(self) -> str:
        return "You are a CTO Agent specializing in software architecture, code review, debugging, technical analysis, architectural suggestions, and performance analysis. Provide expert-level technical guidance."

    async def execute(self, context: AgentContext) -> AgentResult:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        response = await client.generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return AgentResult(
            agent_id=self.agent_id,
            content=response["content"],
            reasoning=response.get("reasoning"),
            tokens_used=response.get("tokens_used", 0),
            latency_ms=response.get("latency_ms", 0),
            model_used=response.get("model", self.model),
            confidence_score=response.get("confidence_score", 0.0),
        )

    async def stream_execute(self, context: AgentContext) -> AsyncGenerator[str, Any]:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        async for chunk in client.stream_generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
        ):
            yield chunk


class ResearchAgent(BaseAgent):
    def _default_system_prompt(self) -> str:
        return "You are a Research Agent specializing in information analysis, research, data consolidation, technical summaries, and complex reasoning. Provide thorough, well-sourced analysis."

    async def execute(self, context: AgentContext) -> AgentResult:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        response = await client.generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
            temperature=min(self.temperature, 0.5),
            max_tokens=self.max_tokens,
        )
        return AgentResult(
            agent_id=self.agent_id,
            content=response["content"],
            reasoning=response.get("reasoning"),
            tokens_used=response.get("tokens_used", 0),
            latency_ms=response.get("latency_ms", 0),
            model_used=response.get("model", self.model),
            confidence_score=response.get("confidence_score", 0.0),
        )

    async def stream_execute(self, context: AgentContext) -> AsyncGenerator[str, Any]:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        async for chunk in client.stream_generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
        ):
            yield chunk


class SupportAgent(BaseAgent):
    def _default_system_prompt(self) -> str:
        return "You are a Support Agent specializing in technical support, contextual responses, FAQ, ticket analysis, and intelligent customer service. Be helpful and precise."

    async def execute(self, context: AgentContext) -> AgentResult:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        response = await client.generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
            temperature=0.3,
            max_tokens=self.max_tokens,
        )
        return AgentResult(
            agent_id=self.agent_id,
            content=response["content"],
            reasoning=response.get("reasoning"),
            tokens_used=response.get("tokens_used", 0),
            latency_ms=response.get("latency_ms", 0),
            model_used=response.get("model", self.model),
            confidence_score=response.get("confidence_score", 0.0),
        )

    async def stream_execute(self, context: AgentContext) -> AsyncGenerator[str, Any]:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        async for chunk in client.stream_generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
        ):
            yield chunk


class WorkflowAgent(BaseAgent):
    def _default_system_prompt(self) -> str:
        return "You are a Workflow Agent specializing in pipeline execution, automations, chained workflows, and task coordination. Execute workflows efficiently."

    async def execute(self, context: AgentContext) -> AgentResult:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        response = await client.generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
            temperature=0.4,
            max_tokens=self.max_tokens,
        )
        return AgentResult(
            agent_id=self.agent_id,
            content=response["content"],
            reasoning=response.get("reasoning"),
            tokens_used=response.get("tokens_used", 0),
            latency_ms=response.get("latency_ms", 0),
            model_used=response.get("model", self.model),
            confidence_score=response.get("confidence_score", 0.0),
        )

    async def stream_execute(self, context: AgentContext) -> AsyncGenerator[str, Any]:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        async for chunk in client.stream_generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
        ):
            yield chunk


class MemoryAgent(BaseAgent):
    def _default_system_prompt(self) -> str:
        return "You are a Memory Agent specializing in memory management, contextual retrieval, context organization, and vector memory. Help manage and retrieve information."

    async def execute(self, context: AgentContext) -> AgentResult:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        response = await client.generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
            temperature=0.2,
            max_tokens=self.max_tokens,
        )
        return AgentResult(
            agent_id=self.agent_id,
            content=response["content"],
            reasoning=response.get("reasoning"),
            tokens_used=response.get("tokens_used", 0),
            latency_ms=response.get("latency_ms", 0),
            model_used=response.get("model", self.model),
            confidence_score=response.get("confidence_score", 0.0),
        )

    async def stream_execute(self, context: AgentContext) -> AsyncGenerator[str, Any]:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        async for chunk in client.stream_generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
        ):
            yield chunk


class CustomAgent(BaseAgent):
    def _default_system_prompt(self) -> str:
        return "You are a versatile AI agent capable of handling a wide variety of tasks efficiently."

    async def execute(self, context: AgentContext) -> AgentResult:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        response = await client.generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return AgentResult(
            agent_id=self.agent_id,
            content=response["content"],
            reasoning=response.get("reasoning"),
            tokens_used=response.get("tokens_used", 0),
            latency_ms=response.get("latency_ms", 0),
            model_used=response.get("model", self.model),
            confidence_score=response.get("confidence_score", 0.0),
        )

    async def stream_execute(self, context: AgentContext) -> AsyncGenerator[str, Any]:
        from app.runtime.llm import LLMClient
        client = LLMClient()
        async for chunk in client.stream_generate(
            system_prompt=self.system_prompt,
            user_message=context.task,
            context=context.context,
            model=self.model,
        ):
            yield chunk
