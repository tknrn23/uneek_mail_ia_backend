from app.infrastructure.ai.json_extract import extract_json_array, extract_json_object
from app.infrastructure.ai.models.llm_model_factory import LLMModelFactory
from app.infrastructure.ai.prompt_loader import get_prompt
from app.interface.api.dto.contact_dto import ContactExtraction
import json


class ContactExtractionService:
    def __init__(self):
        self.llm_factory = LLMModelFactory()
        self.llm = self.llm_factory.load_model()

    async def extract_contacts(self, text: str) -> list[ContactExtraction]:
        prompt = get_prompt("contact_extraction", text=text)
        response = await self.llm.generate(prompt)

        # Try array first (all contacts)
        json_str = extract_json_array(response)
        if json_str:
            try:
                data = json.loads(json_str)
                if isinstance(data, list):
                    return [ContactExtraction(**item) for item in data if isinstance(item, dict)]
            except (json.JSONDecodeError, TypeError):
                pass

        # Fallback: single object (backward compat)
        json_str = extract_json_object(response)
        if json_str:
            try:
                data = json.loads(json_str)
                if isinstance(data, dict):
                    return [ContactExtraction(**data)]
            except (json.JSONDecodeError, TypeError):
                pass

        return []
