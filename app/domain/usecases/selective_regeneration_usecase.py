from app.infrastructure.ai.services.selective_regeneration_service import (
    SelectiveRegenerationService,
)


class SelectiveRegenerationUseCase:
    def __init__(self, regeneration_service: SelectiveRegenerationService):
        self.regeneration_service = regeneration_service

    async def execute(
        self, full_text: str, selected_text: str, instruction: str
    ) -> str:
        return await self.regeneration_service.regenerate(
            full_text=full_text,
            selected_text=selected_text,
            instruction=instruction,
        )
