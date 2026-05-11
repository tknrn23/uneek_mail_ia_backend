from fastapi import APIRouter, Header, HTTPException
from typing import Optional

from app.domain.usecases.mail_create_from_instructions_usecase import (
    MailCreateFromInstructionsUseCase,
)
from app.domain.repositories.mail_version_repository import MailVersionRepository
from app.interface.api.dto.mail_create_from_instructions_dto import (
    MailCreateFromInstructionsRequest,
    MailCreateFromInstructionsResponse,
)

USER_ID_HEADER = "x-user-id"


class MailCreateFromInstructionsControllers:
    def __init__(
        self,
        usecase: MailCreateFromInstructionsUseCase,
        version_repository: Optional[MailVersionRepository] = None,
    ):
        self.usecase = usecase
        self.version_repository = version_repository
        self.router = APIRouter(prefix="/mail", tags=["Mail Creation"])
        self._setup_routes()

    def _setup_routes(self):
        @self.router.post(
            "/create-from-instructions",
            response_model=MailCreateFromInstructionsResponse,
        )
        async def create_from_instructions(
            request: MailCreateFromInstructionsRequest,
            x_user_id: Optional[str] = Header(None, alias=USER_ID_HEADER),
        ):
            if not x_user_id or not x_user_id.strip():
                raise HTTPException(400, detail="Header X-User-Id is required")
            instruction = (request.instruction or "").strip()
            if not instruction:
                raise HTTPException(
                    400,
                    detail="instruction est requise et ne peut pas être vide.",
                )
            user_id = x_user_id.strip()
            message_id = (request.message_id or "").strip() or None

            subject, body = await self.usecase.execute(
                instruction=instruction,
                tonalite=request.tonalite or "style_utilisateur",
                longueur=request.longueur,
                user_id=user_id,
                conversation_context=request.conversation_context,
                message_id=message_id,
                recipient=request.recipient,
            )

            if message_id and self.version_repository and body:
                self.version_repository.save_version(
                    message_id,
                    user_id,
                    body,
                    "create_from_instructions",
                )
            return MailCreateFromInstructionsResponse(subject=subject, body=body)
