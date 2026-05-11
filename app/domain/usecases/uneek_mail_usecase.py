"""Use case pour la recuperation des mails via UneekMail."""

from app.domain.repositories.uneek_mail_repository import UneekMailRepository
from app.interface.api.dto.mail_dto import (
    MailListResponse,
    MailDetail,
    ThreadResponse,
)


class UneekMailUseCase:
    """Orchestration pour la recuperation des mails."""

    def __init__(self, repository: UneekMailRepository):
        self.repository = repository

    async def list_mails(
        self,
        page: int = 1,
        per_page: int = 20,
    ) -> MailListResponse:
        """Liste les mails."""
        return await self.repository.list_mails(page=page, per_page=per_page)

    async def get_mail(self, mail_id: str) -> MailDetail:
        """Recupere le detail d'un mail."""
        return await self.repository.get_mail(mail_id)

    async def get_thread(self, mail_id: str) -> ThreadResponse:
        """Recupere le fil de discussion d'un mail."""
        return await self.repository.get_thread(mail_id)
