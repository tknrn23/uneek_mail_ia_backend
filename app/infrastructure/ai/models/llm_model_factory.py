from langchain_community.chat_models.openai import ChatOpenAI

from app.core.config import Settings
from app.infrastructure.ai.models.groq_model import GroqModel
from app.infrastructure.ai.models.llm_model_repository import LLMModelRepository
from app.infrastructure.ai.models.chat_open_ai_models import ChatOpenAIModel
from app.infrastructure.ai.models.mistral_model import MistralModel


class LLMModelFactory:
    def __init__(self):
        self.settings = Settings()
        self.model_name = self.settings.LLM_TYPE

    def load_model(
        self,
        temperature: float | None = None,
        top_p: float | None = None,
    ) -> LLMModelRepository:
        if self.model_name == "openai":
            kwargs = {}
            if temperature is not None:
                kwargs["temperature"] = temperature
            if top_p is not None:
                kwargs["top_p"] = top_p
            return ChatOpenAIModel(client=ChatOpenAI(api_key="", **kwargs))
        elif self.model_name == "deepseek":
            chat_open_ai = ChatOpenAI(
                model=self.settings.DEEPSEEK_MODEL,
                api_key=self.settings.DEEPSEEK_API_KEY,
                base_url="https://api.deepseek.com/v1",
                temperature=temperature if temperature is not None else 1,
                max_tokens=4096,
                model_kwargs={"response_format": {"type": "json_object"}}
            )
            return ChatOpenAIModel(client=chat_open_ai)
        elif self.model_name == "mistral":
            return MistralModel(temperature=temperature, top_p=top_p)
        elif self.model_name == "groq":
            return GroqModel(temperature=temperature, top_p=top_p)
        else:
            raise ValueError(f"Model {self.model_name} is not supported.")
