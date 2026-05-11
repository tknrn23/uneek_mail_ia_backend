from typing import List, Dict, Any, Optional
from app.domain.repositories.vector_index_repository import VectorIndexRepository


class VectorIndexUseCase:
    def __init__(
        self,
        vector_repository: VectorIndexRepository,
        indexed_registry: Optional[Any] = None,
    ):
        self.vector_repository = vector_repository
        self.indexed_registry = indexed_registry

    async def index_text(self, text: str, metadata: Dict[str, Any], user_id: str) -> str:
        source_id = metadata.get("source_id")
        if source_id and self.indexed_registry and self.indexed_registry.is_indexed(user_id, source_id):
            return "already_indexed"
        status = await self.vector_repository.index_text(text, metadata, user_id)
        if source_id and self.indexed_registry and status == "indexed":
            self.indexed_registry.mark_indexed(user_id, source_id)
        return status

    async def search(self, query: str, limit: int = 5, user_id: str = "") -> List[Dict[str, Any]]:
        return await self.vector_repository.search(query, limit, user_id)
