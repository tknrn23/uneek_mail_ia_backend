"""Use case pour la création d'un brouillon de mail à partir d'une instruction textuelle."""

from typing import Optional, Tuple

from app.infrastructure.ai.services.mail_create_from_instructions_service import (
    MailCreateFromInstructionsService,
)


class MailCreateFromInstructionsUseCase:
    def __init__(self, service: MailCreateFromInstructionsService):
        self.service = service

    async def execute(
        self,
        instruction: str,
        tonalite: str = "style_utilisateur",
        longueur: Optional[str] = None,
        user_id: Optional[str] = None,
        conversation_context: Optional[str] = None,
        message_id: Optional[str] = None,
        recipient: Optional[str] = None,
    ) -> Tuple[str, str]:
        """Retourne (subject, body)."""
        return await self.service.create(
            instruction=instruction,
            tonalite=tonalite or "style_utilisateur",
            longueur=longueur,
            user_id=user_id,
            conversation_context=conversation_context,
            message_id=message_id,
            recipient=recipient,
        )
