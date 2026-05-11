from pydantic import BaseModel
from typing import Optional, List


class MailSuggestRequest(BaseModel):
    to: Optional[str] = None
    subject: Optional[str] = None
    current_body: Optional[str] = None  # Texte saisi par l'utilisateur à réécrire selon tonalité/longueur
    tonalite: str = "style_utilisateur"  # style_utilisateur | formal | informal | professional | courteous
    longueur: Optional[str] = None  # court | moyen | long
    message_id: Optional[str] = None  # Id du message/thread pour lier les versions
    source: Optional[str] = None  # "user" (défaut) | "rh" pour suggestion RH


class MailSuggestResponse(BaseModel):
    suggestions: List[str]  # 1 ou 2 versions selon premier appel / follow-up
