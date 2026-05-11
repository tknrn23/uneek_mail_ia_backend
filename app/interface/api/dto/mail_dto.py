from pydantic import BaseModel
from typing import List, Optional


class MailListItem(BaseModel):
    """Element de liste de mails."""
    id: str
    subject: str
    sender: str
    date: str
    snippet: Optional[str] = None


class MailListResponse(BaseModel):
    """Reponse liste des mails."""
    mails: List[MailListItem]
    total: Optional[int] = None
    page: Optional[int] = None
    per_page: Optional[int] = None


class MailDetail(BaseModel):
    """Detail d'un mail."""
    id: str
    subject: str
    sender: str
    recipients: Optional[List[str]] = None
    date: str
    body: str
    attachments: Optional[List[dict]] = None


class ThreadMessage(BaseModel):
    """Un message dans un fil de discussion."""
    sender: Optional[str] = None
    subject: Optional[str] = None
    body: str
    date: Optional[str] = None


class ThreadResponse(BaseModel):
    """Reponse fil de discussion."""
    mail_id: str
    thread: List[ThreadMessage]
