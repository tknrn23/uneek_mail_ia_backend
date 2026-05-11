from fastapi import APIRouter, Header, HTTPException
from typing import Optional

from app.domain.usecases.selective_regeneration_usecase import (
    SelectiveRegenerationUseCase,
)
from app.domain.repositories.mail_version_repository import MailVersionRepository
from app.interface.api.dto.selective_regeneration_dto import (
    SelectiveRegenerationRequest,
    SelectiveRegenerationResponse,
)

USER_ID_HEADER = "x-user-id"


class SelectiveRegenerationControllers:
    def __init__(
        self,
        usecase: SelectiveRegenerationUseCase,
        version_repository: Optional[MailVersionRepository] = None,
    ):
        self.usecase = usecase
        self.version_repository = version_repository
        self.router = APIRouter(
            prefix="/mail",
            tags=["Selective Regeneration"],
        )
        self._setup_routes()

    def _setup_routes(self):
        @self.router.post(
            "/regenerate-selection",
            response_model=SelectiveRegenerationResponse,
        )
        async def regenerate_selection(
            request: SelectiveRegenerationRequest,
            x_user_id: Optional[str] = Header(None, alias=USER_ID_HEADER),
        ):
            full_text = (request.full_text or "").strip()
            selected_text = (request.selected_text or "").strip()
            instruction = (request.instruction or "").strip()
            if not full_text:
                raise HTTPException(
                    400,
                    detail="full_text est requis et ne peut pas être vide.",
                )
            if not selected_text:
                raise HTTPException(
                    400,
                    detail="selected_text est requis. Sélectionnez une partie du texte.",
                )
            if not instruction:
                raise HTTPException(
                    400,
                    detail="instruction est requise. Indiquez comment modifier la sélection.",
                )
            revised = await self.usecase.execute(
                full_text=full_text,
                selected_text=selected_text,
                instruction=instruction,
            )
            message_id = (request.message_id or "").strip() or None
            if (
                message_id
                and x_user_id
                and (x_user_id := x_user_id.strip())
                and self.version_repository
            ):
                self.version_repository.save_version(
                    message_id,
                    x_user_id,
                    revised,
                    "partial_ai_edit",
                )
            return SelectiveRegenerationResponse(revised_text=revised)
