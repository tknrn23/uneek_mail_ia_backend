"""Client HTTP pour l'API UneekMail."""

import httpx
from typing import List, Optional

from app.core.config import get_settings
from app.interface.api.dto.mail_dto import (
    MailListItem,
    MailListResponse,
    MailDetail,
    ThreadMessage,
    ThreadResponse,
)


class UneekMailClientError(Exception):
    """Erreur lors de l'appel a l'API UneekMail."""
    pass


class UneekMailClient:
    """Client HTTP pour consommer l'API UneekMail."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: float = 10.0,
    ):
        settings = get_settings()
        self.base_url = (base_url or settings.UNEEK_MAIL_BASE_URL).rstrip("/")
        self.api_key = api_key or settings.UNEEK_MAIL_API_KEY
        self.timeout = timeout

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    async def list_mails(
        self,
        page: int = 1,
        per_page: int = 20,
    ) -> MailListResponse:
        """Recupere la liste des mails."""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(
                f"{self.base_url}/api/v1/mails",
                params={"page": page, "per_page": per_page},
                headers=self._headers(),
            )
            if response.status_code >= 400:
                raise UneekMailClientError(
                    f"UneekMail API error {response.status_code}: {response.text}"
                )
            data = response.json()
            return self._parse_mail_list_response(data, page, per_page)

    def _parse_mail_list_response(
        self,
        data: dict,
        page: int,
        per_page: int,
    ) -> MailListResponse:
        """Parse la reponse liste selon differents formats possibles."""
        mails_data = data.get("mails", data.get("data", []))
        if isinstance(mails_data, list):
            mails = [MailListItem(**m) if isinstance(m, dict) else m for m in mails_data]
        else:
            mails = []
        return MailListResponse(
            mails=mails,
            total=data.get("total"),
            page=data.get("page", page),
            per_page=data.get("per_page", per_page),
        )

    async def get_mail(self, mail_id: str) -> MailDetail:
        """Recupere le detail d'un mail."""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(
                f"{self.base_url}/api/v1/mails/{mail_id}",
                headers=self._headers(),
            )
            if response.status_code == 404:
                raise UneekMailClientError(f"Mail {mail_id} not found")
            if response.status_code >= 400:
                raise UneekMailClientError(
                    f"UneekMail API error {response.status_code}: {response.text}"
                )
            data = response.json()
            return MailDetail(**data)

    async def get_thread(self, mail_id: str) -> ThreadResponse:
        """Recupere le fil de discussion d'un mail."""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(
                f"{self.base_url}/api/v1/mails/{mail_id}/thread",
                headers=self._headers(),
            )
            if response.status_code == 404:
                raise UneekMailClientError(f"Mail {mail_id} not found")
            if response.status_code >= 400:
                raise UneekMailClientError(
                    f"UneekMail API error {response.status_code}: {response.text}"
                )
            data = response.json()
            thread_data = data.get("thread", data.get("messages", []))
            thread = [
                ThreadMessage(**m) if isinstance(m, dict) else m for m in thread_data
            ]
            return ThreadResponse(
                mail_id=data.get("mail_id", mail_id),
                thread=thread,
            )
