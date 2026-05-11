from app.infrastructure.ai.models.llm_model_factory import LLMModelFactory
from app.infrastructure.ai.prompt_loader import get_prompt


class LinguisticCorrectionService:
    def __init__(self):
        self.llm_factory = LLMModelFactory()
        self.llm = self.llm_factory.load_model()

    async def correct(self, text: str) -> str:
        if not (text or text.strip()):
            return ""
        prompt = get_prompt("linguistic_correction", text=text.strip())
        response = await self.llm.generate(prompt)
        return (response or "").strip()
