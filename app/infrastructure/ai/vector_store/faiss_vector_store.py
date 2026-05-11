import os
from typing import List, Dict, Any
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from app.core.config import get_settings
from app.domain.repositories.vector_index_repository import VectorIndexRepository
from app.infrastructure.ai.services.mistral_embedding_service import EmbeddingUnavailableError

# Limite Mistral embed ~8190 tokens ; ~4 chars/token -> ~6000 caractères par chunk pour rester large
CHUNK_SIZE = 6000
CHUNK_OVERLAP = 200


def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Découpe le texte en tronçons pour rester sous la limite de l'API d'embedding."""
    text = (text or "").strip()
    if not text or len(text) <= chunk_size:
        return [text] if text else []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if end < len(text):
            # Éviter de couper en plein mot
            last_space = chunk.rfind(" ")
            if last_space > chunk_size // 2:
                end = start + last_space + 1
                chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap if overlap else end
    return chunks


class FAISSVectorStore(VectorIndexRepository):
    """Index vectoriel FAISS : un index par user_id (stockage sur disque par user)."""

    def __init__(self, embedding_service):
        self.settings = get_settings()
        self.embeddings = embedding_service.get_embeddings_model()
        self.base_path = self.settings.VECTOR_INDEX_PATH
        self._store_cache: Dict[str, Any] = {}

    def _get_store_for_user(self, user_id: str):
        if user_id in self._store_cache:
            return self._store_cache[user_id]
        index_path = os.path.join(self.base_path, user_id)
        os.makedirs(index_path, exist_ok=True)
        if os.path.exists(os.path.join(index_path, "index.faiss")):
            vs = FAISS.load_local(index_path, self.embeddings, allow_dangerous_deserialization=True)
        else:
            initial_doc = Document(page_content="Initialization", metadata={"source": "system"})
            vs = FAISS.from_documents([initial_doc], self.embeddings)
            vs.save_local(index_path)
        self._store_cache[user_id] = vs
        return vs

    async def index_text(self, text: str, metadata: Dict[str, Any], user_id: str) -> str:
        if not (text or "").strip():
            return "indexed"
        chunks = _chunk_text(text)
        if not chunks:
            return "indexed"
        try:
            vector_store = self._get_store_for_user(user_id)
            index_path = os.path.join(self.base_path, user_id)
            docs = []
            for i, chunk in enumerate(chunks):
                meta = {**metadata, "chunk_index": i, "total_chunks": len(chunks)}
                docs.append(Document(page_content=chunk, metadata=meta))
            vector_store.add_documents(docs)
            vector_store.save_local(index_path)
            return "indexed"
        except EmbeddingUnavailableError:
            return "embedding_unavailable"
        except KeyError as e:
            if str(e) == "'data'":
                return "embedding_unavailable"
            raise

    async def search(self, query: str, limit: int = 5, user_id: str = "") -> List[Dict[str, Any]]:
        try:
            vector_store = self._get_store_for_user(user_id)
            docs = vector_store.similarity_search(query, k=limit)
            filtered = [
                doc for doc in docs
                if doc.metadata.get("source") != "system" and doc.page_content.strip() != "Initialization"
            ]
            return [{"content": doc.page_content, "metadata": doc.metadata} for doc in filtered]
        except EmbeddingUnavailableError:
            return []
        except KeyError as e:
            if str(e) == "'data'":
                return []
            raise
