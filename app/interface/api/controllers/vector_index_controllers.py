from fastapi import APIRouter, Header, HTTPException
from app.domain.usecases.vector_index_usecase import VectorIndexUseCase
from app.interface.api.dto.vector_index_dto import IndexRequest, SearchRequest, SearchResult
from typing import List, Optional

USER_ID_HEADER = "x-user-id"


class VectorIndexControllers:
    def __init__(self, vector_usecase: VectorIndexUseCase):
        self.vector_usecase = vector_usecase
        self.router = APIRouter(prefix="/vector", tags=["Vector Indexing"])
        self._setup_routes()

    def _setup_routes(self):
        @self.router.post("/index")
        async def index_text(
            request: IndexRequest,
            x_user_id: Optional[str] = Header(None, alias=USER_ID_HEADER),
        ):
            if not x_user_id or not x_user_id.strip():
                raise HTTPException(400, detail="Header X-User-Id is required")
            status = await self.vector_usecase.index_text(
                request.text, request.metadata, x_user_id.strip()
            )
            if status == "embedding_unavailable":
                raise HTTPException(
                    503,
                    detail="Embedding service unavailable. Check MISTRAL_API_KEY and network.",
                )
            return {"status": status}

        @self.router.post("/search", response_model=List[SearchResult])
        async def search(
            request: SearchRequest,
            x_user_id: Optional[str] = Header(None, alias=USER_ID_HEADER),
        ):
            if not x_user_id or not x_user_id.strip():
                raise HTTPException(400, detail="Header X-User-Id is required")
            results = await self.vector_usecase.search(
                request.query, request.limit, x_user_id.strip()
            )
            return results
