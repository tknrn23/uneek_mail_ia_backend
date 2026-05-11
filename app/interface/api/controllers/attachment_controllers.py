import json
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, Header, HTTPException
from app.domain.usecases.process_attachment_usecase import ProcessAttachmentUseCase

USER_ID_HEADER = "x-user-id"


class AttachmentControllers:
    def __init__(self, process_usecase: ProcessAttachmentUseCase):
        self.process_usecase = process_usecase
        self.router = APIRouter(prefix="/attachments", tags=["Attachments"])
        self._setup_routes()

    def _setup_routes(self):
        @self.router.post("/process")
        async def process_attachment(
            file: UploadFile = File(...),
            metadata: str = Form("{}"),
            x_user_id: Optional[str] = Header(None, alias=USER_ID_HEADER),
        ):
            if not x_user_id or not x_user_id.strip():
                raise HTTPException(400, detail="Header X-User-Id is required")
            try:
                meta_dict = json.loads(metadata)
            except Exception:
                meta_dict = {}
            result = await self.process_usecase.process_and_index(
                file.file,
                file.filename,
                meta_dict,
                x_user_id.strip(),
            )
            return result
