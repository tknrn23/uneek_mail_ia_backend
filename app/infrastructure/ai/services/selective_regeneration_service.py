from app.infrastructure.ai.models.llm_model_factory import LLMModelFactory
from app.infrastructure.ai.prompt_loader import get_prompt


class SelectiveRegenerationService:
    def __init__(self):
        self.llm_factory = LLMModelFactory()
        self.llm = self.llm_factory.load_model()

    async def regenerate(self, full_text: str, selected_text: str, instruction: str) -> str:
        if not (full_text or full_text.strip()):
            return ""
        if not (selected_text or selected_text.strip()):
            return full_text.strip()
        if not (instruction or instruction.strip()):
            return full_text.strip()
        prompt = get_prompt(
            "selective_regeneration",
            full_text=full_text.strip(),
            selected_text=selected_text.strip(),
            instruction=instruction.strip(),
        )
        response = await self.llm.generate(prompt)
        return (response or full_text).strip()
