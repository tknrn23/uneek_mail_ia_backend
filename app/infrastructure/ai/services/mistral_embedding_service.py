from langchain_mistralai import MistralAIEmbeddings
from langchain_core.embeddings import Embeddings
from app.core.config import get_settings


class EmbeddingUnavailableError(Exception):
    """Raised when the embedding API returns an error (e.g. invalid key, missing 'data')."""

    pass


class _SafeMistralEmbeddings(Embeddings):
    """Wrapper that catches KeyError('data') from Mistral API error responses and raises EmbeddingUnavailableError."""

    def __init__(self, embeddings: MistralAIEmbeddings):
        self._embeddings = embeddings

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        try:
            return self._embeddings.embed_documents(texts)
        except KeyError as e:
            if str(e) == "'data'":
                raise EmbeddingUnavailableError(
                    "Mistral embeddings API returned a response without 'data'. "
                    "Check MISTRAL_API_KEY and that the embedding model is valid."
                ) from e
            raise

    def embed_query(self, text: str) -> list[float]:
        try:
            return self._embeddings.embed_query(text)
        except KeyError as e:
            if str(e) == "'data'":
                raise EmbeddingUnavailableError(
                    "Mistral embeddings API returned a response without 'data'. "
                    "Check MISTRAL_API_KEY and that the embedding model is valid."
                ) from e
            raise


class MistralEmbeddingService:
    def __init__(self):
        self.settings = get_settings()
        raw = MistralAIEmbeddings(
            mistral_api_key=self.settings.MISTRAL_API_KEY,
            model="mistral-embed",
        )
        self.embeddings = _SafeMistralEmbeddings(raw)

    def get_embeddings_model(self):
        return self.embeddings
