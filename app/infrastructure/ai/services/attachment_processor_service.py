import io
import os
from typing import BinaryIO
from pypdf import PdfReader
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
from app.core.config import get_settings
from app.domain.repositories.document_processor_repository import DocumentProcessorRepository

class AttachmentProcessorService(DocumentProcessorRepository):
    def __init__(self):
        self.settings = get_settings()
        # Ensure tesseract is in PATH or specified by env
        pytesseract.pytesseract.tesseract_cmd = self.settings.TESSERACT_CMD

    async def extract_text(self, file: BinaryIO, filename: str) -> str:
        extension = filename.split('.')[-1].lower()
        file_bytes = file.read()
        
        if extension == 'pdf':
            return await self._process_pdf(file_bytes)
        elif extension in ['png', 'jpg', 'jpeg', 'tiff', 'bmp']:
            return await self._process_image(file_bytes)
        elif extension in ['txt', 'csv']:
            return file_bytes.decode('utf-8', errors='ignore')
        else:
            return f"Unsupported file type: {extension}"

    async def _process_pdf(self, file_bytes: bytes) -> str:
        text = ""
        # 1. Try text extraction with pypdf
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        except Exception as e:
            text = f"Error reading PDF text: {str(e)}"

        # 2. If text is too short or empty, try OCR
        if len(text.strip()) < 10:
            try:
                # Need poppler for this
                kwargs = {}
                if self.settings.POPPLER_PATH:
                    kwargs["poppler_path"] = self.settings.POPPLER_PATH
                images = convert_from_bytes(file_bytes, **kwargs)
                text = ""
                for img in images:
                    text += pytesseract.image_to_string(img) + "\n"
            except Exception as e:
                if not text:
                    text = f"OCR failed and no text extracted: {str(e)}"
        
        return text

    async def _process_image(self, file_bytes: bytes) -> str:
        try:
            image = Image.open(io.BytesIO(file_bytes))
            return pytesseract.image_to_string(image)
        except Exception as e:
            return f"Error processing image: {str(e)}"
