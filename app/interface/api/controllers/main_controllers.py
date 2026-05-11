from fastapi import APIRouter

from app.core.config import get_settings
from app.infrastructure.ai.services.mistral_embedding_service import MistralEmbeddingService
from app.infrastructure.ai.vector_store.faiss_vector_store import FAISSVectorStore
from app.infrastructure.persistence.indexed_registry import IndexedRegistry
from app.infrastructure.persistence.contact_repository import ContactRepository
from app.infrastructure.persistence.mail_version_repository import MailVersionRepositoryImpl
from app.domain.usecases.vector_index_usecase import VectorIndexUseCase
from app.interface.api.controllers.vector_index_controllers import VectorIndexControllers

from app.infrastructure.ai.services.attachment_processor_service import AttachmentProcessorService
from app.domain.usecases.process_attachment_usecase import ProcessAttachmentUseCase
from app.interface.api.controllers.attachment_controllers import AttachmentControllers
from app.infrastructure.ai.services.contact_extraction_service import ContactExtractionService
from app.domain.usecases.extract_contact_usecase import ExtractContactUseCase
from app.interface.api.controllers.contact_controllers import ContactControllers
from app.infrastructure.uneek_mail.uneek_mail_client import UneekMailClient
from app.infrastructure.uneek_mail.uneek_mail_repository import UneekMailRepositoryImpl
from app.domain.usecases.uneek_mail_usecase import UneekMailUseCase
from app.interface.api.controllers.uneek_mail_controllers import UneekMailControllers
from app.infrastructure.ai.services.linguistic_correction_service import LinguisticCorrectionService
from app.domain.usecases.linguistic_correction_usecase import LinguisticCorrectionUseCase
from app.interface.api.controllers.linguistic_correction_controllers import LinguisticCorrectionControllers
from app.infrastructure.ai.services.mail_suggestion_service import MailSuggestionService
from app.domain.usecases.mail_suggestion_usecase import MailSuggestionUseCase
from app.interface.api.controllers.mail_suggest_controllers import MailSuggestControllers
from app.infrastructure.ai.services.selective_regeneration_service import (
    SelectiveRegenerationService,
)
from app.domain.usecases.selective_regeneration_usecase import (
    SelectiveRegenerationUseCase,
)
from app.interface.api.controllers.selective_regeneration_controllers import (
    SelectiveRegenerationControllers,
)
from app.infrastructure.ai.services.mail_create_from_instructions_service import (
    MailCreateFromInstructionsService,
)
from app.domain.usecases.mail_create_from_instructions_usecase import (
    MailCreateFromInstructionsUseCase,
)
from app.interface.api.controllers.mail_create_from_instructions_controllers import (
    MailCreateFromInstructionsControllers,
)

# Vector Indexing setup (index par user + registre déduplication)
settings = get_settings()
embedding_service = MistralEmbeddingService()
vector_store = FAISSVectorStore(embedding_service)
indexed_registry = IndexedRegistry(settings.INDEXED_REGISTRY_DB_PATH)
vector_usecase = VectorIndexUseCase(vector_store, indexed_registry)

# Attachment processing setup
doc_processor = AttachmentProcessorService()
process_attachment_usecase = ProcessAttachmentUseCase(doc_processor, vector_usecase)

# Contact extraction + base contacts (déduplication)
contact_service = ContactExtractionService()
extract_contact_usecase = ExtractContactUseCase(contact_service)
contact_repository = ContactRepository(settings.CONTACTS_DB_PATH)

router = APIRouter()
router.include_router(VectorIndexControllers(vector_usecase).router)
router.include_router(AttachmentControllers(process_attachment_usecase).router)
router.include_router(ContactControllers(extract_contact_usecase, contact_repository).router)

# UneekMail - connectivité messagerie
uneek_mail_client = UneekMailClient()
uneek_mail_repository = UneekMailRepositoryImpl(uneek_mail_client)
uneek_mail_usecase = UneekMailUseCase(uneek_mail_repository)
router.include_router(UneekMailControllers(uneek_mail_usecase).router)

# Correction linguistique (orthographe, grammaire, syntaxe)
linguistic_correction_service = LinguisticCorrectionService()
linguistic_correction_usecase = LinguisticCorrectionUseCase(linguistic_correction_service)
router.include_router(LinguisticCorrectionControllers(linguistic_correction_usecase).router)

# Suggestion de mail avec tonalité paramétrable + gestion des versions
mail_version_repository = MailVersionRepositoryImpl(settings.MAIL_VERSIONS_DB_PATH)
mail_suggestion_service = MailSuggestionService(vector_usecase, mail_version_repository)
mail_suggestion_usecase = MailSuggestionUseCase(mail_suggestion_service)
router.include_router(
    MailSuggestControllers(mail_suggestion_usecase, mail_version_repository).router
)

# Création de mail via instructions (brouillon sujet + corps) + versioning
mail_create_from_instructions_service = MailCreateFromInstructionsService(
    vector_usecase, mail_version_repository
)
mail_create_from_instructions_usecase = MailCreateFromInstructionsUseCase(
    mail_create_from_instructions_service
)
router.include_router(
    MailCreateFromInstructionsControllers(
        mail_create_from_instructions_usecase, mail_version_repository
    ).router
)

# Régénération sélective (modification d'une partie du texte via instruction conversationnelle)
selective_regeneration_service = SelectiveRegenerationService()
selective_regeneration_usecase = SelectiveRegenerationUseCase(
    selective_regeneration_service
)
router.include_router(
    SelectiveRegenerationControllers(
        selective_regeneration_usecase, mail_version_repository
    ).router
)
