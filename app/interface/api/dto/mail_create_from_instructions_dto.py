from pydantic import BaseModel
from typing import Optional


class MailCreateFromInstructionsRequest(BaseModel):
    instruction: str
    tonalite: Optional[str] = "style_utilisateur"
    longueur: Optional[str] = None
    conversation_context: Optional[str] = None
    message_id: Optional[str] = None
    recipient: Optional[str] = None


class MailCreateFromInstructionsResponse(BaseModel):
    subject: str
    body: str
