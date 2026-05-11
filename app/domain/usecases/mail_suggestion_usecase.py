from typing import List, Optional

from app.infrastructure.ai.services.mail_suggestion_service import MailSuggestionService


class MailSuggestionUseCase:
    def __init__(self, mail_suggestion_service: MailSuggestionService):
        self.mail_suggestion_service = mail_suggestion_service

    async def execute(
        self,
        to: Optional[str],
        subject: Optional[str],
        current_body: Optional[str],
        tonalite: str,
        longueur: Optional[str],
        user_id: str,
        message_id: Optional[str] = None,
        source: Optional[str] = None,
    ) -> List[str]:
        return await self.mail_suggestion_service.suggest(
            to=to,
            subject=subject,
            current_body=current_body,
            tonalite=tonalite,
            longueur=longueur,
            user_id=user_id,
            message_id=message_id,
            source=source,
        )
