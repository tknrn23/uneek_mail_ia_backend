import asyncio

from groq.types.chat import ChatCompletionUserMessageParam, ChatCompletionAssistantMessageParam

from app.core.config import Settings
from app.domain.entities.history_llm import HistoryLLM
from app.infrastructure.ai.models.llm_model_repository import LLMModelRepository

from groq import Groq
class GroqModel(LLMModelRepository):
    def __init__(
        self,
        temperature: float | None = None,
        top_p: float | None = None,
    ):
        self.settings = Settings()
        self.temperature = temperature
        self.top_p = top_p
        self.client = Groq(api_key=self.settings.GROQ_API_KEY)

    def _extra_kwargs(self) -> dict:
        kwargs = {}
        if self.temperature is not None:
            kwargs["temperature"] = self.temperature
        if self.top_p is not None:
            kwargs["top_p"] = self.top_p
        return kwargs

    async def generate(self, prompt: str) -> str:
        response = await asyncio.to_thread(
            self.client.chat.completions.create,
            model=self.settings.GROQ_MODEL,
            messages=[ChatCompletionUserMessageParam(content=prompt, role="user")],
            **self._extra_kwargs(),
        )
        return response.choices[0].message.content

    async def generate_history(self, history: list[HistoryLLM]) -> str:
        messages = []
        for item in history:
            if item.role == "assistant":
                messages.append(ChatCompletionAssistantMessageParam(content=item.content, role="assistant"))
            else:
                messages.append(ChatCompletionUserMessageParam(content=item.content, role="user"))

        response = await asyncio.to_thread(
            self.client.chat.completions.create,
            model=self.settings.GROQ_MODEL,
            messages=messages,
            **self._extra_kwargs(),
        )
        return response.choices[0].message.content
