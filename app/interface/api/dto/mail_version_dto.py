"""DTOs pour l'API des versions de suggestions mail."""
from pydantic import BaseModel
from typing import List


class MailVersionItem(BaseModel):
    id: str
    body: str
    source: str
    created_at: str


class MailVersionDetail(BaseModel):
    id: str
    message_id: str
    user_id: str
    body: str
    source: str
    created_at: str


class MailVersionsResponse(BaseModel):
    versions: List[MailVersionItem]
