from pydantic import BaseModel


class LinguisticCorrectionRequest(BaseModel):
    text: str


class LinguisticCorrectionResponse(BaseModel):
    corrected_text: str
