"""Controleurs pour les endpoints de recuperation des mails via UneekMail."""

from fastapi import APIRouter, HTTPException, Query

from app.domain.usecases.uneek_mail_usecase import UneekMailUseCase
from app.interface.api.dto.mail_dto import (
    MailListResponse,
    MailDetail,
    ThreadResponse,
)
from app.infrastructure.uneek_mail.uneek_mail_client import UneekMailClientError


class UneekMailControllers:
    """Controleurs pour les mails recuperes via UneekMail."""

    def __init__(self, usecase: UneekMailUseCase):
        self.usecase = usecase
        self.router = APIRouter(prefix="/mails", tags=["UneekMail"])
        self._setup_routes()

    def _setup_routes(self):
        @self.router.get("/", response_model=MailListResponse)
        async def list_mails(
            page: int = Query(1, ge=1),
            per_page: int = Query(20, ge=1, le=100),
        ):
            """Liste les mails avec pagination."""
            try:
                return await self.usecase.list_mails(page=page, per_page=per_page)
            except UneekMailClientError as e:
                raise HTTPException(status_code=502, detail=str(e))

        @self.router.get("/{mail_id}", response_model=MailDetail)
        async def get_mail(mail_id: str):
            """Recupere le detail d'un mail."""
            try:
                return await self.usecase.get_mail(mail_id)
            except UneekMailClientError as e:
                if "not found" in str(e).lower():
                    raise HTTPException(status_code=404, detail=str(e))
                raise HTTPException(status_code=502, detail=str(e))

        @self.router.get("/{mail_id}/thread", response_model=ThreadResponse)
        async def get_thread(mail_id: str):
            """Recupere le fil de discussion d'un mail."""
            try:
                return await self.usecase.get_thread(mail_id)
            except UneekMailClientError as e:
                if "not found" in str(e).lower():
                    raise HTTPException(status_code=404, detail=str(e))
                raise HTTPException(status_code=502, detail=str(e))
