from abc import ABC, abstractmethod
from typing import List, Dict, Any

class VectorIndexRepository(ABC):
    @abstractmethod
    async def index_text(self, text: str, metadata: Dict[str, Any], user_id: str) -> str:
        """Indexes a text for the given user and returns status."""
        pass

    @abstractmethod
    async def search(self, query: str, limit: int = 5, user_id: str = "") -> List[Dict[str, Any]]:
        """Searches for similar texts in the given user's index."""
        pass
