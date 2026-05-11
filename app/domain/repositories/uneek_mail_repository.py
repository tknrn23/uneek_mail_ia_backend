from abc import ABC, abstractmethod
from typing import List

from app.interface.api.dto.mail_dto import (
    MailListItem,
    MailListResponse,
    MailDetail,
    ThreadResponse,
)


class UneekMailRepository(ABC):
    """Interface pour la recuperation des mails via UneekMail."""

    @abstractmethod
    async def list_mails(self, page: int = 1, per_page: int = 20) -> MailListResponse:
        """Liste les mails avec pagination."""
        pass

    @abstractmethod
    async def get_mail(self, mail_id: str) -> MailDetail:
        """Recupere le detail d'un mail."""
        pass

    @abstractmethod
    async def get_thread(self, mail_id: str) -> ThreadResponse:
        """Recupere le fil de discussion d'un mail."""
        pass
