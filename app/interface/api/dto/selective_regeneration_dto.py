from pydantic import BaseModel
from typing import Optional


class SelectiveRegenerationRequest(BaseModel):
    full_text: str
    selected_text: str
    instruction: str
    message_id: Optional[str] = None  # Pour persister la version en base


class SelectiveRegenerationResponse(BaseModel):
    revised_text: str
