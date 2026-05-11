"""Implementation HTTP du repository UneekMail."""

from app.domain.repositories.uneek_mail_repository import UneekMailRepository
from app.infrastructure.uneek_mail.uneek_mail_client import UneekMailClient
from app.interface.api.dto.mail_dto import MailListResponse, MailDetail, ThreadResponse


class UneekMailRepositoryImpl(UneekMailRepository):
    """Implementation du repository via l'API UneekMail."""

    def __init__(self, client: UneekMailClient):
        self.client = client

    async def list_mails(self, page: int = 1, per_page: int = 20) -> MailListResponse:
        return await self.client.list_mails(page=page, per_page=per_page)

    async def get_mail(self, mail_id: str) -> MailDetail:
        return await self.client.get_mail(mail_id)

    async def get_thread(self, mail_id: str) -> ThreadResponse:
        return await self.client.get_thread(mail_id)
