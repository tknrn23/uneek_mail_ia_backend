from fastapi import APIRouter

from app.domain.usecases.linguistic_correction_usecase import LinguisticCorrectionUseCase
from app.interface.api.dto.linguistic_correction_dto import (
    LinguisticCorrectionRequest,
    LinguisticCorrectionResponse,
)


class LinguisticCorrectionControllers:
    def __init__(self, usecase: LinguisticCorrectionUseCase):
        self.usecase = usecase
        self.router = APIRouter(prefix="/linguistic-correction", tags=["Linguistic Correction"])
        self._setup_routes()

    def _setup_routes(self):
        @self.router.post("", response_model=LinguisticCorrectionResponse)
        async def correct(request: LinguisticCorrectionRequest):
            corrected = await self.usecase.execute(request.text)
            return LinguisticCorrectionResponse(corrected_text=corrected)
