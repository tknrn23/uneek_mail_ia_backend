from typing import BinaryIO, Dict, Any
from app.domain.repositories.document_processor_repository import DocumentProcessorRepository
from app.domain.usecases.vector_index_usecase import VectorIndexUseCase


class ProcessAttachmentUseCase:
    def __init__(self, doc_processor: DocumentProcessorRepository, vector_usecase: VectorIndexUseCase):
        self.doc_processor = doc_processor
        self.vector_usecase = vector_usecase

    async def process_and_index(
        self,
        file: BinaryIO,
        filename: str,
        metadata: Dict[str, Any],
        user_id: str,
    ) -> Dict[str, Any]:
        extracted_text = await self.doc_processor.extract_text(file, filename)

        indexed = False
        already_indexed = False
        index_error: str | None = None

        if extracted_text and not extracted_text.startswith("Error") and not extracted_text.startswith("Unsupported"):
            source_id = metadata.get("source_id") or metadata.get("attachment_id")
            if not source_id and metadata.get("mail_id"):
                source_id = f"{metadata.get('mail_id')}:{filename}"
            elif not source_id:
                source_id = f"attachment:{filename}"
            meta = {**metadata, "filename": filename, "source_id": source_id}
            try:
                status = await self.vector_usecase.index_text(extracted_text, meta, user_id)
                indexed = status == "indexed"
                already_indexed = status == "already_indexed"
            except Exception as e:
                index_error = str(e)

        result: Dict[str, Any] = {
            "filename": filename,
            "extracted_text": extracted_text,
            "indexed": indexed,
            "already_indexed": already_indexed,
        }
        if index_error is not None:
            result["index_error"] = index_error
        return result
