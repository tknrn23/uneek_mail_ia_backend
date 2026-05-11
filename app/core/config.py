from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DEEPSEEK_MODEL: str = ""
    DEEPSEEK_API_KEY: str = ""
    LLM_TYPE: str = ""

    MISTRAL_API_KEY: str = ""
    MISTRAL_MODEL: str = ""
    MISTRAL_TIMEOUT: int = 120
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = ""
    GROQ_MODEL: str = ""
    VECTOR_INDEX_PATH: str = "storage/vector_index"
    INDEXED_REGISTRY_DB_PATH: str = "storage/indexed_sources.db"
    CONTACTS_DB_PATH: str = "storage/contacts.db"
    MAIL_VERSIONS_DB_PATH: str = "storage/mail_versions.db"
    TESSERACT_CMD: str = "tesseract"
    POPPLER_PATH: Optional[str] = None

    # UneekMail API
    UNEEK_MAIL_BASE_URL: str = "http://localhost:3000"
    UNEEK_MAIL_API_KEY: Optional[str] = None

    class Config:
        env_file = ".env"
        extra = "allow"


@lru_cache()
def get_settings():
    return Settings()
