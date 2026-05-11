from app.infrastructure.ai.services.linguistic_correction_service import LinguisticCorrectionService


class LinguisticCorrectionUseCase:
    def __init__(self, correction_service: LinguisticCorrectionService):
        self.correction_service = correction_service

    async def execute(self, text: str) -> str:
        return await self.correction_service.correct(text)
