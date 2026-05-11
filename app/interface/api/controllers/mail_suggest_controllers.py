from fastapi import APIRouter, Header, HTTPException, Query
from typing import Optional

from app.domain.usecases.mail_suggestion_usecase import MailSuggestionUseCase
from app.domain.repositories.mail_version_repository import MailVersionRepository
from app.interface.api.dto.mail_suggest_dto import MailSuggestRequest, MailSuggestResponse
from app.interface.api.dto.mail_version_dto import MailVersionsResponse, MailVersionItem, MailVersionDetail

USER_ID_HEADER = "x-user-id"


class MailSuggestControllers:
    def __init__(
        self,
        mail_suggestion_usecase: MailSuggestionUseCase,
        version_repository: Optional[MailVersionRepository] = None,
    ):
        self.usecase = mail_suggestion_usecase
        self.version_repository = version_repository
        self.router = APIRouter(prefix="/mail", tags=["Mail Suggestion"])
        self._setup_routes()

    def _setup_routes(self):
        @self.router.post("/suggest", response_model=MailSuggestResponse)
        async def suggest(
            request: MailSuggestRequest,
            x_user_id: Optional[str] = Header(None, alias=USER_ID_HEADER),
        ):
            if not x_user_id or not x_user_id.strip():
                raise HTTPException(400, detail="Header X-User-Id is required")
            suggestions = await self.usecase.execute(
                to=request.to,
                subject=request.subject,
                current_body=request.current_body,
                tonalite=request.tonalite or "style_utilisateur",
                longueur=request.longueur,
                user_id=x_user_id.strip(),
                message_id=request.message_id,
                source=request.source,
            )
            return MailSuggestResponse(suggestions=suggestions)

        @self.router.get("/versions/{version_id}", response_model=MailVersionDetail)
        async def get_version_by_id(version_id: str):
            if not self.version_repository:
                raise HTTPException(503, detail="Version repository not configured")
            version = self.version_repository.get_version_by_id(version_id)
            if version is None:
                raise HTTPException(404, detail=f"Version '{version_id}' introuvable")
            return MailVersionDetail(**version)

        @self.router.get("/versions", response_model=MailVersionsResponse)
        async def get_versions(
            message_id: str = Query(..., description="Id de la conversation (versions filtrées par user_id + conversation_id)"),
            x_user_id: Optional[str] = Header(None, alias=USER_ID_HEADER),
        ):
            if not x_user_id or not x_user_id.strip():
                raise HTTPException(400, detail="Header X-User-Id is required")
            if not self.version_repository:
                raise HTTPException(503, detail="Version repository not configured")
            # Versions = celles liées à cet user_id et à cette conversation (message_id)
            versions = self.version_repository.get_versions_by_message_and_user(
                message_id.strip(), x_user_id.strip()
            )
            return MailVersionsResponse(
                versions=[
                    MailVersionItem(
                        id=v["id"],
                        body=v["body"],
                        source=v["source"],
                        created_at=v["created_at"],
                    )
                    for v in versions
                ]
            )
