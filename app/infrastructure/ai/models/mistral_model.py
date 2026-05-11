"""Modele Mistral - compatible avec plusieurs versions du SDK mistralai."""

from app.core.config import Settings
from app.core.exceptions import LLMConfigurationError
from app.domain.entities.history_llm import HistoryLLM
from app.infrastructure.ai.models.llm_model_repository import LLMModelRepository

# Compatibilite SDK : nouveau (Mistral) vs ancien (MistralClient)
try:
    from mistralai import Mistral, UserMessage, AssistantMessage, SystemMessage
    _USE_LEGACY = False
except ImportError:
    try:
        from mistralai.client import MistralClient
        _USE_LEGACY = True
    except ImportError:
        from mistralai import MistralClient
        _USE_LEGACY = True


def _to_messages_modern(history: list[HistoryLLM]):
    out = []
    for item in history:
        if item.role == "user":
            out.append(UserMessage(content=item.content))
        elif item.role == "assistant":
            out.append(AssistantMessage(content=item.content))
        elif item.role == "system":
            out.append(SystemMessage(content=item.content))
        else:
            out.append(UserMessage(content=item.content))
    return out


def _to_messages_legacy(history: list[HistoryLLM]):
    return [{"role": item.role, "content": item.content} for item in history]


class MistralModel(LLMModelRepository):
    def __init__(
        self,
        temperature: float | None = None,
        top_p: float | None = None,
    ):
        self.settings = Settings()
        self.temperature = temperature
        self.top_p = top_p
        timeout = self.settings.MISTRAL_TIMEOUT
        if _USE_LEGACY:
            self.client = MistralClient(
                api_key=self.settings.MISTRAL_API_KEY,
                timeout=timeout,
            )
        else:
            self.client = Mistral(
                api_key=self.settings.MISTRAL_API_KEY,
                timeout_ms=timeout * 1000,
            )

    def _validate_required_settings(self) -> None:
        if not (self.settings.MISTRAL_API_KEY or "").strip():
            raise LLMConfigurationError(
                "MISTRAL_API_KEY is missing. Configure it in .env to use AI endpoints."
            )
        if not (self.settings.MISTRAL_MODEL or "").strip():
            raise LLMConfigurationError(
                "MISTRAL_MODEL is missing. Configure it in .env to use AI endpoints."
            )

    @staticmethod
    def _map_provider_exception(exc: Exception) -> None:
        message = str(exc)
        if "Illegal header value" in message or "Bearer " in message:
            raise LLMConfigurationError(
                "Mistral authentication failed. Check MISTRAL_API_KEY in .env."
            ) from exc
        if "Unauthorized" in message or "401" in message:
            raise LLMConfigurationError(
                "Mistral authentication failed. Check MISTRAL_API_KEY in .env."
            ) from exc
        raise exc

    def _extra_kwargs(self) -> dict:
        kwargs = {}
        if self.temperature is not None:
            kwargs["temperature"] = self.temperature
        if self.top_p is not None:
            kwargs["top_p"] = self.top_p
        return kwargs

    async def generate(self, prompt: str) -> str:
        self._validate_required_settings()
        try:
            if _USE_LEGACY:
                response = self.client.chat(
                    model=self.settings.MISTRAL_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    **self._extra_kwargs(),
                )
            else:
                response = self.client.chat.complete(
                    model=self.settings.MISTRAL_MODEL,
                    messages=[UserMessage(content=prompt)],
                    **self._extra_kwargs(),
                )
        except Exception as e:
            self._map_provider_exception(e)
        return response.choices[0].message.content

    async def generate_history(self, history: list[HistoryLLM]) -> str:
        self._validate_required_settings()
        try:
            if _USE_LEGACY:
                messages = _to_messages_legacy(history)
                response = self.client.chat(
                    model=self.settings.MISTRAL_MODEL,
                    messages=messages,
                    **self._extra_kwargs(),
                )
            else:
                messages = _to_messages_modern(history)
                response = self.client.chat.complete(
                    model=self.settings.MISTRAL_MODEL,
                    messages=messages,
                    **self._extra_kwargs(),
                )
        except Exception as e:
            self._map_provider_exception(e)
        return response.choices[0].message.content
