import json
from typing import Optional, List, Tuple

from app.infrastructure.ai.json_extract import extract_json_array, extract_json_object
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
    """Retire les blocs markdown ```json ... ``` autour du contenu."""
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


def _extract_body_from_item(item) -> Optional[str]:
    """Extrait le texte du body depuis un élément (str, dict, list)."""
    if item is None:
        return None
    if isinstance(item, str):
        s = item.strip()
        return s if s else None
    if isinstance(item, dict):
        for key in ("content", "body", "text", "mail", "message", "version"):
            val = item.get(key)
            if val and isinstance(val, str) and val.strip():
                return val.strip()
        return None
    if isinstance(item, list) and len(item) == 1:
        return _extract_body_from_item(item[0])
    return None


def _strip_json_wrapper(text: str) -> str:
    """Retire les crochets/guillemets JSON résiduels autour du contenu brut."""
    s = text.strip()
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if inner.startswith('"') and inner.endswith('"'):
            inner = inner[1:-1].replace('\\"', '"').strip()
        if inner:
            return inner
    return s


def _parse_suggestions(raw: str) -> List[str]:
    """Parse la réponse LLM pour en extraire les suggestions de body mail."""
    if not raw:
        return []

    json_str = extract_json_array(raw)
    if json_str:
        try:
            data = json.loads(json_str)
            if isinstance(data, list):
                results = []
                for item in data:
                    text = _extract_body_from_item(item)
                    if text:
                        results.append(text)
                if results:
                    return results
        except (json.JSONDecodeError, TypeError):
            cleaned = _strip_json_wrapper(json_str)
            if cleaned and cleaned != json_str.strip():
                return [cleaned]

    json_obj = extract_json_object(raw)
    if json_obj:
        try:
            data = json.loads(json_obj)
            if isinstance(data, dict):
                text = _extract_body_from_item(data)
                if text:
                    return [text]
        except (json.JSONDecodeError, TypeError):
            pass

    cleaned = _strip_json_wrapper(raw)
    return [cleaned] if cleaned.strip() else []


REPLY_MARKER = "Conversation à laquelle répondre:"
SUMMARY_SEP = "\n\n---\n\n"
SUMMARY_HEADER = "Résumé de la conversation:"
LAST_MESSAGE_HEADER = "Dernier message auquel répondre:"


def _extract_thread_for_summary(current_body: str) -> Optional[str]:
    """Extrait le fil de conversation brut à partir du current_body en mode réponse."""
    if REPLY_MARKER not in current_body:
        return None
    start = current_body.find(REPLY_MARKER) + len(REPLY_MARKER)
    rest = current_body[start:].strip()
    if not rest:
        return None
    end_markers = ["\n\nRédige une réponse", "\n\nTu écris", "\n\nRédige "]
    for m in end_markers:
        idx = rest.find(m)
        if idx != -1:
            rest = rest[:idx]
    return rest.strip() or None


def _parse_summary_response(response: str) -> Tuple[str, str]:
    """Parse la réponse du LLM (résumé + dernier message). Retourne (summary, last_message)."""
    summary = ""
    last_message = ""
    raw = (response or "").strip()
    if SUMMARY_SEP in raw:
        parts = raw.split(SUMMARY_SEP, 1)
        first = (parts[0] or "").strip()
        second = (parts[1] or "").strip()
        if SUMMARY_HEADER in first:
            summary = first.replace(SUMMARY_HEADER, "", 1).strip()
        if LAST_MESSAGE_HEADER in second:
            last_message = second.replace(LAST_MESSAGE_HEADER, "", 1).strip()
    else:
        if SUMMARY_HEADER in raw:
            summary = raw.replace(SUMMARY_HEADER, "", 1).strip()
        if LAST_MESSAGE_HEADER in raw:
            idx = raw.find(LAST_MESSAGE_HEADER)
            last_message = raw[idx + len(LAST_MESSAGE_HEADER) :].strip()
    return summary, last_message


SUGGESTION_SOURCE_USER = "suggestion"
SUGGESTION_SOURCE_RH = "rh_suggestion"



class MailSuggestionService:
    def __init__(
        self,
        vector_usecase: VectorIndexUseCase,
        version_repository: Optional[MailVersionRepository] = None,
    ):
        self.vector_usecase = vector_usecase
        self.version_repository = version_repository
        self.llm_factory = LLMModelFactory()
        self.llm = self.llm_factory.load_model(temperature=0.8, top_p=0.9)

    async def suggest(
        self,
        to: Optional[str],
        subject: Optional[str],
        current_body: Optional[str],
        tonalite: str,
        longueur: Optional[str],
        user_id: str,
        message_id: Optional[str] = None,
        source: Optional[str] = None,
    ) -> List[str]:
        current_body = (current_body or "").strip()
        if not current_body:
            current_body = "(Aucun texte fourni.)"
        message_id = (message_id or "").strip() or None

        style_examples = "Aucun exemple de style fourni."
        conversation_summary = "—"
        last_message = "—"

        is_reply = REPLY_MARKER in current_body
        thread_text = _extract_thread_for_summary(current_body) if is_reply else None

        if is_reply and thread_text and user_id:
            query_parts = []
            if subject:
                query_parts.append(subject.strip())
            query_parts.append((thread_text or "")[:600])
            query = " ".join(query_parts) if query_parts else "conversation email"
            try:
                results = await self.vector_usecase.search(query, limit=8, user_id=user_id)
                indexed_context_block = "Aucun contexte indexé supplémentaire."
                if results:
                    chunks = [
                        (r.get("content") or "").strip()
                        for r in results
                        if r.get("content")
                    ]
                    if chunks:
                        indexed_context_block = (
                            "Contexte indexé (messages et pièces jointes) :\n\n"
                            + "\n\n---\n\n".join(chunks[:8])
                        )
                summary_prompt = get_prompt(
                    "mail_conversation_summary",
                    conversation_text=thread_text,
                    indexed_context_block=indexed_context_block,
                )
                summary_raw = (
                    (await self.llm.generate(summary_prompt)) or ""
                ).strip()
                conversation_summary, last_message = _parse_summary_response(
                    summary_raw
                )
                if not conversation_summary:
                    conversation_summary = "—"
                if not last_message:
                    last_message = "—"
            except Exception:
                pass

        if not is_reply and tonalite == "style_utilisateur" and user_id:
            query_parts = []
            if subject:
                query_parts.append(subject.strip())
            if current_body and current_body != "(Aucun texte fourni.)":
                query_parts.append(current_body[:500])
            query = " ".join(query_parts) if query_parts else "email professionnel"
            try:
                results = await self.vector_usecase.search(
                    query, limit=8, user_id=user_id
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

        tonalite_label = TONALITE_LABELS.get(tonalite, tonalite)
        longueur_label = LONGUEUR_LABELS.get(longueur, longueur or "Non spécifié")
        recipient = (to or "").strip() or "—"

        # 1 suggestion, en s'appuyant sur les 5 dernières versions (base de données) pour éviter les répétitions
        num_versions = 1
        versions_to_avoid = "Aucune version récente à éviter."
        source_type = SUGGESTION_SOURCE_RH if (source or "").strip().lower() == "rh" else SUGGESTION_SOURCE_USER

        if message_id and self.version_repository:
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
                        + "\n\n---\n\n".join(f"Version rejetée {i+1} :\n{b}" for i, b in enumerate(bodies))
                    )

        diversity_rule = (
            "DIVERSITÉ OBLIGATOIRE : chaque version doit être profondément différente des autres :\n"
            "- ouverture différente\n"
            "- structure différente\n"
            "- angle différent\n"
            "- vocabulaire différent"
            if num_versions > 1
            else ""
        )

        prompt = get_prompt(
            "mail_suggestion",
            current_body=current_body,
            style_examples=style_examples,
            tonalite=tonalite_label,
            longueur=longueur_label,
            conversation_summary=conversation_summary,
            last_message=last_message,
            recipient=recipient,
            num_versions=num_versions,
            versions_to_avoid=versions_to_avoid,
            diversity_rule=diversity_rule,
        )
        raw = (await self.llm.generate(prompt) or "").strip()
        raw = _strip_markdown_fences(raw)
        suggestions = _parse_suggestions(raw)
        suggestions = suggestions[:num_versions]

        if suggestions and message_id and self.version_repository:
            for body in suggestions:
                self.version_repository.save_version(
                    message_id, user_id, body, source_type
                )

        return suggestions
