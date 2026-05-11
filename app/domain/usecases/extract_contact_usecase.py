from app.infrastructure.ai.services.contact_extraction_service import ContactExtractionService
from app.interface.api.dto.contact_dto import ContactExtraction

class ExtractContactUseCase:
    def __init__(self, extraction_service: ContactExtractionService):
        self.extraction_service = extraction_service

    async def execute(self, text: str) -> list[ContactExtraction]:
        return await self.extraction_service.extract_contacts(text)
