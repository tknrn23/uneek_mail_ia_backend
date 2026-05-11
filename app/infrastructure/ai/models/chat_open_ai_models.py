from langchain_community.chat_models.openai import ChatOpenAI

from app.domain.entities.history_llm import HistoryLLM
from app.infrastructure.ai.models.llm_model_repository import LLMModelRepository


class ChatOpenAIModel(LLMModelRepository):
    def __init__(self, client: ChatOpenAI):
        self.client = client

    async def generate(self, prompt: str) -> str:
        response = await self.client.ainvoke(prompt)
        return response.content

    async def generate_history(self, history: list[HistoryLLM]) -> str:
        messages = []
        for item in history:
            messages.append({"role": item.role, "content": item.content})

        response = await self.client.ainvoke(messages)
        return response.content