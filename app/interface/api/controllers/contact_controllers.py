from typing import List

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from app.domain.usecases.extract_contact_usecase import ExtractContactUseCase
from app.infrastructure.persistence.contact_repository import ContactRepository
from app.interface.api.dto.contact_dto import ContactExtraction, ContactSaved


class ExtractionRequest(BaseModel):
    text: str


class ContactControllers:
    def __init__(self, usecase: ExtractContactUseCase, contact_repository: ContactRepository):
        self.usecase = usecase
        self.contact_repository = contact_repository
        self.router = APIRouter(prefix="/contacts", tags=["Contact Extraction"])
        self._setup_routes()

    def _setup_routes(self):
        @self.router.post("/extract", response_model=List[ContactExtraction])
        async def extract_contact(request: ExtractionRequest):
            return await self.usecase.execute(request.text)

        @self.router.post("/extract-and-save", response_model=List[ContactSaved])
        async def extract_and_save(
            request: ExtractionRequest,
            x_user_id: str | None = Header(None, alias="X-User-Id"),
        ):
            if not (x_user_id and x_user_id.strip()):
                raise HTTPException(400, "Header X-User-Id requis pour enregistrer les contacts.")
            extracted = await self.usecase.execute(request.text)
            saved: List[ContactSaved] = []
            for c in extracted:
                saved.append(self.contact_repository.upsert(x_user_id.strip(), c))
            return saved

        @self.router.get("", response_model=List[ContactSaved])
        async def list_contacts(
            x_user_id: str | None = Header(None, alias="X-User-Id"),
        ):
            if not (x_user_id and x_user_id.strip()):
                raise HTTPException(400, "Header X-User-Id requis pour lister les contacts.")
            return self.contact_repository.list_by_user(x_user_id.strip())
