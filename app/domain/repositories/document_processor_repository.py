from abc import ABC, abstractmethod
from typing import BinaryIO, Optional

class DocumentProcessorRepository(ABC):
    @abstractmethod
    async def extract_text(self, file: BinaryIO, filename: str) -> str:
        """Extracts text from a document or image."""
        pass
