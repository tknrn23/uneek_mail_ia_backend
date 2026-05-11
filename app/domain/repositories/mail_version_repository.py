"""Interface du repository des versions de suggestions mail."""
from abc import ABC, abstractmethod
from typing import List, Optional


class MailVersionRepository(ABC):
    """Repository pour persister et récupérer les versions de corps de mail."""

    @abstractmethod
    def save_version(
        self,
        message_id: str,
        user_id: str,
        body: str,
        source: str,
    ) -> str:
        """Enregistre une version. Retourne l'id de la version créée."""
        pass

    @abstractmethod
    def get_versions_by_message_and_user(
        self,
        message_id: str,
        user_id: str,
        limit: Optional[int] = None,
    ) -> List[dict]:
        """Retourne les versions pour (conversation_id, user_id), triées par created_at DESC. message_id = id de la conversation."""
        pass

    @abstractmethod
    def get_version_by_id(self, version_id: str) -> Optional[dict]:
        """Retourne une version par son id, ou None si elle n'existe pas."""
        pass
