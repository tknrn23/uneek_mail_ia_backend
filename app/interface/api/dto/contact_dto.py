from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, field_validator


class ContactExtraction(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None
    adresse: Optional[str] = None
    email: Optional[str] = None
    telephone: Optional[str] = None
    fonction: Optional[str] = None
    entreprise: Optional[str] = None

    @field_validator("telephone", "email", "adresse", mode="before")
    @classmethod
    def coerce_list_to_str(cls, v: Any) -> Optional[str]:
        if isinstance(v, list):
            parts = [str(item) for item in v if item is not None]
            return ", ".join(parts) if parts else None
        return v


class ContactSaved(ContactExtraction):
    """Contact persisté en base (après déduplication)."""
    id: str
    user_id: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
