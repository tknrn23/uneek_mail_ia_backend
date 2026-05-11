from abc import ABC, abstractmethod

from app.domain.entities.history_llm import HistoryLLM


class LLMModelRepository(ABC):
    @abstractmethod
    async def generate(self, prompt: str) -> str:
        pass

    @abstractmethod
    async def generate_history(self, history: list[HistoryLLM]) -> str:
        pass
