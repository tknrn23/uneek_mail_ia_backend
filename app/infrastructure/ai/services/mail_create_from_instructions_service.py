import json
from typing import Optional, Tuple

from app.infrastructure.ai.json_extract import extract_json_object
from app.infrastructure.ai.models.llm_model_factory import LLMModelFactory
from app.infrastructure.ai.prompt_loader import get_prompt
from app.domain.usecases.vector_index_usecase import VectorIndexUseCase
from app.domain.repositories.mail_version_repository import MailVersionRepository


TONALITE_LABELS = {
    "style_utilisateur": "Style de l'utilisateur (basé sur ses mails indexés)",
    "formal": "Formel",
    "informal": "Informel",
    "professional": "Professionnel",
    "courteous": "Courtois",
}

LONGUEUR_LABELS = {
    "court": "Court",
    "moyen": "Moyen",
    "long": "Long",
    "": "Non spécifié",
    None: "Non spécifié",
}


def _strip_markdown_fences(text: str) -> str:
    t = text.strip()
    if not t.startswith("```"):
        return t
    lines = t.split("\n")
    start = 0
    end = len(lines)
    if lines[0].strip().startswith("```"):
        start = 1
    if end > start and lines[end - 1].strip() == "```":
        end -= 1
    inner = "\n".join(lines[start:end]).strip()
    if inner.lower().startswith("json"):
        inner = inner[4:].strip()
    return inner


class MailCreateFromInstructionsService:
    def __init__(
        self,
        vector_usecase: VectorIndexUseCase,
        version_repository: Optional[MailVersionRepository] = None,
    ):
        self.vector_usecase = vector_usecase
        self.version_repository = version_repository
        self.llm_factory = LLMModelFactory()
        self.llm = self.llm_factory.load_model()

    async def create(
        self,
        instruction: str,
        tonalite: str,
        longueur: Optional[str],
        user_id: Optional[str],
        conversation_context: Optional[str] = None,
        message_id: Optional[str] = None,
        recipient: Optional[str] = None,
    ) -> Tuple[str, str]:
        instruction = (instruction or "").strip()
        if not instruction:
            return ("", "")

        conversation_context_block = (
            (conversation_context or "").strip()
            if conversation_context
            else "Aucun (nouveau mail, pas une réponse)."
        )

        style_examples = "Aucun exemple fourni."
        if tonalite == "style_utilisateur" and user_id:
            try:
                results = await self.vector_usecase.search(
                    instruction, limit=5, user_id=user_id
                )
                if results:
                    chunks = [
                        (r.get("content") or "").strip()
                        for r in results
                        if r.get("content")
                    ]
                    if chunks:
                        numbered = "\n\n---\n\n".join(
                            f"[Exemple {i+1}]\n{c}" for i, c in enumerate(chunks)
                        )
                        style_examples = numbered
            except Exception:
                pass

        versions_to_avoid = "Aucune version récente à éviter."
        message_id = (message_id or "").strip() or None
        if message_id and user_id and self.version_repository:
            last_versions = self.version_repository.get_versions_by_message_and_user(
                message_id, user_id, limit=5
            )
            if last_versions:
                bodies = [
                    (e.get("body") or "").strip()
                    for e in last_versions
                    if (e.get("body") or "").strip()
                ]
                if bodies:
                    versions_to_avoid = (
                        "Les versions suivantes ont DÉJÀ été proposées et rejetées par l'utilisateur. "
                        "Ta nouvelle version doit être RADICALEMENT DIFFÉRENTE : autre structure, autre angle, autre ouverture, autre longueur si possible.\n\n"
                        + "\n\n---\n\n".join(
                            f"Version rejetée {i+1} :\n{b}"
                            for i, b in enumerate(bodies)
                        )
                    )

        tonalite_label = TONALITE_LABELS.get(tonalite, tonalite or "Style utilisateur")
        longueur_label = LONGUEUR_LABELS.get(longueur, longueur or "Non spécifié")
        recipient_label = (recipient or "").strip() or "—"

        prompt = get_prompt(
            "mail_create_from_instructions",
            instruction=instruction,
            conversation_context=conversation_context_block,
            tonalite=tonalite_label,
            longueur=longueur_label,
            style_examples=style_examples,
            versions_to_avoid=versions_to_avoid,
            recipient=recipient_label,
        )
        raw = (await self.llm.generate(prompt) or "").strip()
        raw = _strip_markdown_fences(raw)
        json_str = extract_json_object(raw)
        if not json_str:
            return ("", raw if raw else "")
        try:
            data = json.loads(json_str)
            if isinstance(data, dict):
                subject = (data.get("subject") or "").strip()
                body = (data.get("body") or "").strip()
                return (subject, body)
            return ("", raw)
        except (json.JSONDecodeError, TypeError):
            return ("", raw)
