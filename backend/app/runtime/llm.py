import time
from typing import Any, AsyncGenerator, Optional
from openai import AsyncOpenAI
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("llm_client")


class LLMClient:
    def __init__(self):
        self.openai_client: Optional[AsyncOpenAI] = None
        self.ollama_client: Optional[AsyncOpenAI] = None
        self._init_clients()

    def _init_clients(self) -> None:
        if settings.OPENAI_API_KEY:
            self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        try:
            self.ollama_client = AsyncOpenAI(
                base_url=f"{settings.OLLAMA_BASE_URL}/v1",
                api_key="ollama",
            )
        except Exception as e:
            logger.warning("ollama_client_init_failed", error=str(e))

    def _select_model(self, preferred_model: str) -> tuple[str, Any]:
        if preferred_model and preferred_model != settings.OLLAMA_MODEL:
            if self.openai_client:
                return preferred_model, self.openai_client
        if self.ollama_client:
            return settings.OLLAMA_MODEL, self.ollama_client
        if self.openai_client:
            return settings.FALLBACK_MODEL, self.openai_client
        raise RuntimeError("No LLM client available")

    async def generate(
        self,
        system_prompt: str,
        user_message: str,
        context: Optional[dict[str, Any]] = None,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> dict[str, Any]:
        start_time = time.time()
        model_name, client = self._select_model(model)

        messages = [{"role": "system", "content": system_prompt}]
        if context:
            context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
            messages.append({"role": "system", "content": f"Context:\n{context_str}"})
        messages.append({"role": "user", "content": user_message})

        try:
            response = await client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            latency_ms = int((time.time() - start_time) * 1000)
            choice = response.choices[0]
            return {
                "content": choice.message.content or "",
                "reasoning": getattr(choice.message, "reasoning_content", None),
                "tokens_used": response.usage.total_tokens if response.usage else 0,
                "latency_ms": latency_ms,
                "model": model_name,
                "confidence_score": 0.95 if choice.finish_reason == "stop" else 0.7,
            }
        except Exception as e:
            if client != self.openai_client and self.openai_client:
                logger.info("fallback_to_openai", model=model_name, error=str(e))
                return await self.generate(
                    system_prompt=system_prompt,
                    user_message=user_message,
                    context=context,
                    model=settings.FALLBACK_MODEL,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
            raise

    async def stream_generate(
        self,
        system_prompt: str,
        user_message: str,
        context: Optional[dict[str, Any]] = None,
        model: str = "",
        temperature: float = 0.7,
    ) -> AsyncGenerator[str, Any]:
        model_name, client = self._select_model(model)
        messages = [{"role": "system", "content": system_prompt}]
        if context:
            context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
            messages.append({"role": "system", "content": f"Context:\n{context_str}"})
        messages.append({"role": "user", "content": user_message})

        try:
            stream = await client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                stream=True,
            )
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            if client != self.openai_client and self.openai_client:
                logger.info("stream_fallback_to_openai", error=str(e))
                async for chunk in self.stream_generate(
                    system_prompt=system_prompt,
                    user_message=user_message,
                    context=context,
                    model=settings.FALLBACK_MODEL,
                    temperature=temperature,
                ):
                    yield chunk
            else:
                raise

    async def generate_with_tools(
        self,
        system_prompt: str,
        user_message: str,
        tools: list[dict[str, Any]],
        model: str = "",
        temperature: float = 0.7,
    ) -> dict[str, Any]:
        model_name, client = self._select_model(model)
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]
        response = await client.chat.completions.create(
            model=model_name,
            messages=messages,
            tools=tools,
            temperature=temperature,
        )
        choice = response.choices[0]
        return {
            "content": choice.message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                for tc in (choice.message.tool_calls or [])
            ],
            "tokens_used": response.usage.total_tokens if response.usage else 0,
            "model": model_name,
        }
