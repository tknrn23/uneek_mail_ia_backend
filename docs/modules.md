# Modules techniques

[← Retour à l'index](./index.md)

---

## Sommaire

1. [Core](#1-core)
2. [Domain](#2-domain)
   - [Entities](#21-entities)
   - [Repositories (Interfaces)](#22-repositories-interfaces)
   - [Use Cases](#23-use-cases)
3. [Infrastructure](#3-infrastructure)
   - [AI - Modèles LLM](#31-ai---modèles-llm)
   - [AI - Prompts](#32-ai---prompts)
   - [AI - Services](#33-ai---services)
   - [AI - Index vectoriel](#34-ai---index-vectoriel)
   - [AI - Utilitaires](#35-ai---utilitaires)
   - [Persistence](#36-persistence)
   - [UneekMail](#37-uneekmail)
4. [Interface](#4-interface)
   - [Controllers](#41-controllers)
   - [DTOs](#42-dtos)

---

## 1. Core

### `app/core/config.py`

Configuration centralisée de l'application via `pydantic-settings`.

**Classe `Settings`**

Charge automatiquement les variables depuis le fichier `.env` et l'environnement système.

| Attribut | Type | Défaut | Description |
|---|---|---|---|
| `LLM_TYPE` | `str` | `""` | Fournisseur LLM (`groq`, `mistral`, `deepseek`, `openai`) |
| `DEEPSEEK_MODEL` | `str` | `""` | Nom du modèle DeepSeek |
| `DEEPSEEK_API_KEY` | `str` | `""` | Clé API DeepSeek |
| `MISTRAL_API_KEY` | `str` | `""` | Clé API Mistral (requise pour les embeddings) |
| `MISTRAL_MODEL` | `str` | `""` | Nom du modèle Mistral |
| `MISTRAL_TIMEOUT` | `int` | `120` | Timeout des requêtes Mistral |
| `GROQ_API_KEY` | `str` | `""` | Clé API Groq |
| `GROQ_BASE_URL` | `str` | `""` | URL de base Groq |
| `GROQ_MODEL` | `str` | `""` | Nom du modèle Groq |
| `VECTOR_INDEX_PATH` | `str` | `storage/vector_index` | Répertoire des index FAISS |
| `INDEXED_REGISTRY_DB_PATH` | `str` | `storage/indexed_sources.db` | Base de déduplication |
| `CONTACTS_DB_PATH` | `str` | `storage/contacts.db` | Base des contacts |
| `MAIL_VERSIONS_DB_PATH` | `str` | `storage/mail_versions.db` | Base des versions |
| `TESSERACT_CMD` | `str` | `tesseract` | Chemin Tesseract |
| `POPPLER_PATH` | `str?` | `None` | Chemin Poppler |
| `UNEEK_MAIL_BASE_URL` | `str` | `http://localhost:3000` | URL UneekMail |
| `UNEEK_MAIL_API_KEY` | `str?` | `None` | Clé API UneekMail |

**Fonction `get_settings()`** : Retourne l'instance `Settings` (mise en cache via `@lru_cache`).

---

## 2. Domain

### 2.1 Entities

#### `app/domain/entities/history_llm.py`

```python
@dataclass
class HistoryLLM:
    content: str
    role: Literal["user", "assistant"]
```

Représente un message dans l'historique de conversation LLM. Utilisé pour les appels multi-tours avec `generate_history()`.

---

### 2.2 Repositories (Interfaces)

Contrats abstraits (ABC) implémentés dans la couche infrastructure.

#### `DocumentProcessorRepository`

| Méthode | Signature | Description |
|---|---|---|
| `extract_text` | `(file: BinaryIO, filename: str) -> str` | Extrait le texte d'un fichier (PDF, image, texte) |

#### `VectorIndexRepository`

| Méthode | Signature | Description |
|---|---|---|
| `index_text` | `(text, metadata, user_id) -> str` | Indexe un texte avec métadonnées |
| `search` | `(query, limit=5, user_id="") -> List[Dict]` | Recherche sémantique |

#### `MailVersionRepository`

| Méthode | Signature | Description |
|---|---|---|
| `save_version` | `(message_id, user_id, body, source) -> str` | Persiste une version de mail |
| `get_versions_by_message_and_user` | `(message_id, user_id, limit=None) -> List[dict]` | Liste les versions par message/utilisateur |
| `get_version_by_id` | `(version_id) -> Optional[dict]` | Récupère une version par ID |

#### `UneekMailRepository`

| Méthode | Signature | Description |
|---|---|---|
| `list_mails` | `(page=1, per_page=20) -> MailListResponse` | Liste les mails avec pagination |
| `get_mail` | `(mail_id) -> MailDetail` | Récupère un mail par ID |
| `get_thread` | `(mail_id) -> ThreadResponse` | Récupère le fil de discussion |

---

### 2.3 Use Cases

Chaque use case orchestre un workflow métier en déléguant aux services d'infrastructure.

#### `MailSuggestionUseCase`

Génère des suggestions de mail selon tonalité et longueur.

```python
async execute(to, subject, current_body, tonalite, longueur, user_id,
              message_id, source) -> List[str]
```

#### `MailCreateFromInstructionsUseCase`

Crée un email complet (sujet + corps) à partir d'instructions.

```python
async execute(instruction, tonalite, longueur, user_id,
              conversation_context, message_id, recipient) -> Tuple[str, str]
```

#### `SelectiveRegenerationUseCase`

Régénère une portion sélectionnée d'un texte.

```python
async execute(full_text, selected_text, instruction) -> str
```

#### `LinguisticCorrectionUseCase`

Corrige orthographe, grammaire et syntaxe.

```python
async execute(text) -> str
```

#### `ExtractContactUseCase`

Extrait les contacts d'un texte via LLM.

```python
async execute(text) -> list[ContactExtraction]
```

#### `VectorIndexUseCase`

Indexe et recherche dans l'index vectoriel avec déduplication.

```python
async index_text(text, metadata, user_id) -> str
async search(query, limit=5, user_id="") -> List[Dict[str, Any]]
```

#### `ProcessAttachmentUseCase`

Traite une pièce jointe (extraction texte + indexation).

```python
async process_and_index(file, filename, metadata, user_id) -> Dict[str, Any]
```

#### `UneekMailUseCase`

Orchestre les opérations de récupération de mails via UneekMail.

```python
async list_mails(page=1, per_page=20) -> MailListResponse
async get_mail(mail_id) -> MailDetail
async get_thread(mail_id) -> ThreadResponse
```

---

## 3. Infrastructure

### 3.1 AI - Modèles LLM

#### `LLMModelRepository` (Interface)

Contrat commun pour tous les adaptateurs LLM.

| Méthode | Description |
|---|---|
| `generate(prompt) -> str` | Génération simple à partir d'un prompt |
| `generate_history(history: List[HistoryLLM]) -> str` | Génération multi-tours avec historique |

#### `LLMModelFactory`

Factory qui instancie le bon adaptateur LLM selon `LLM_TYPE`.

```python
factory = LLMModelFactory()
model = factory.load_model(temperature=0.7, top_p=0.9)
response = model.generate("Bonjour")
```

**Adaptateurs disponibles :**

| Classe | Fournisseur | SDK utilisé |
|---|---|---|
| `ChatOpenAIModel` | OpenAI / DeepSeek | LangChain `ChatOpenAI` |
| `MistralModel` | Mistral AI | SDK `mistralai` (moderne ou legacy) |
| `GroqModel` | Groq | SDK `groq` |

---

### 3.2 AI - Prompts

Les prompts sont stockés comme des fichiers Python contenant une variable `instruction` (template avec placeholders `{variable}`).

| Fichier | Clé | Description |
|---|---|---|
| `contact_extraction.py` | `contact_extraction` | Extrait tous les contacts d'une conversation email en JSON |
| `linguistic_correction.py` | `linguistic_correction` | Corrige orthographe/grammaire/syntaxe (multilingue) |
| `mail_conversation_summary.py` | `mail_conversation_summary` | Résume une conversation email et extrait le dernier message |
| `mail_create_from_instructions.py` | `mail_create_from_instructions` | Crée un mail (sujet + corps) depuis des instructions |
| `mail_suggestion.py` | `mail_suggestion` | Génère des versions d'email selon tonalité/longueur |
| `selective_regeneration.py` | `selective_regeneration` | Modifie une sélection de texte selon une instruction |

**Chargement via `get_prompt()` :**

```python
from app.infrastructure.ai.prompt_loader import get_prompt

prompt = get_prompt("mail_suggestion", tonalite="formal", longueur="court")
```

---

### 3.3 AI - Services

#### `MailSuggestionService`

Service principal de suggestion d'email. Workflow :
1. Extrait un résumé de la conversation (si `current_body` contient un fil)
2. Recherche le style de l'utilisateur via l'index vectoriel
3. Génère 1 ou 2 suggestions via le LLM
4. Sauvegarde chaque version dans la base `mail_versions`

#### `MailCreateFromInstructionsService`

Crée un email à partir d'une instruction. Workflow :
1. Recherche le style de l'utilisateur via l'index vectoriel
2. Construit le prompt avec instruction, tonalité, contexte et destinataire
3. Appelle le LLM pour générer sujet + corps
4. Parse la réponse JSON et sauvegarde la version

#### `SelectiveRegenerationService`

Régénère une partie sélectionnée d'un texte :
1. Construit le prompt avec le texte complet, la sélection et l'instruction
2. Appelle le LLM
3. Retourne le texte complet avec la sélection modifiée

#### `LinguisticCorrectionService`

Corrige un texte via le LLM avec le prompt `linguistic_correction`.

#### `ContactExtractionService`

Extrait les contacts d'un texte via le LLM. Parse la réponse JSON en liste de `ContactExtraction`.

#### `AttachmentProcessorService`

Implémente `DocumentProcessorRepository`. Extrait le texte selon le type de fichier :

| Type | Méthode |
|---|---|
| PDF | `pypdf.PdfReader` (texte natif) + OCR si nécessaire |
| Image | `pytesseract` via `pdf2image` / `Pillow` |
| Texte/CSV | Lecture directe du flux binaire |

#### `MistralEmbeddingService`

Fournit le modèle d'embeddings Mistral (via LangChain `MistralAIEmbeddings`). Inclut un wrapper `_SafeMistralEmbeddings` qui gère les erreurs API et lève `EmbeddingUnavailableError` en cas de problème.

---

### 3.4 AI - Index vectoriel

#### `FAISSVectorStore`

Implémente `VectorIndexRepository` avec FAISS (Facebook AI Similarity Search).

**Caractéristiques :**
- **Isolation par utilisateur** : un index FAISS distinct par `user_id`
- **Chunking** : les textes longs sont découpés en chunks avant indexation
- **Persistance** : les index sont sauvegardés sur disque dans `VECTOR_INDEX_PATH/{user_id}/`
- **Recherche** : similarité cosinus via les embeddings Mistral

```python
store = FAISSVectorStore(embedding_service)
await store.index_text("contenu", {"source": "email"}, "user-123")
results = await store.search("requête", limit=5, user_id="user-123")
```

---

### 3.5 AI - Utilitaires

#### `prompt_loader.py`

| Fonction | Description |
|---|---|
| `_load_prompt_file(key) -> str` | Charge le template depuis `prompts/{key}.py` (variable `instruction`), avec cache `@lru_cache` |
| `get_prompt(key, **kwargs) -> str` | Retourne le prompt formaté avec les placeholders remplacés |

#### `json_extract.py`

| Fonction | Description |
|---|---|
| `extract_json_object(text) -> str \| None` | Extrait le premier objet JSON `{...}` d'une réponse LLM |
| `extract_json_array(text) -> str \| None` | Extrait le premier tableau JSON `[...]` d'une réponse LLM |

---

### 3.6 Persistence

Toutes les implémentations utilisent **SQLite** pour la simplicité et la portabilité.

#### `ContactRepository`

Stockage des contacts par `user_id` avec **déduplication intelligente** :
- Déduplication par `(user_id, email)` si l'email est renseigné
- Sinon, déduplication par `(user_id, nom, prenom)` si les deux sont renseignés
- Mise à jour des champs existants lors d'un upsert

| Méthode | Description |
|---|---|
| `upsert(user_id, contact) -> ContactSaved` | Insère ou met à jour un contact |
| `list_by_user(user_id) -> list[ContactSaved]` | Liste tous les contacts d'un utilisateur |

#### `MailVersionRepositoryImpl`

Stockage des versions de mail générées. Chaque version est liée à un `message_id`, un `user_id` et une `source` (type de génération).

| Méthode | Description |
|---|---|
| `save_version(message_id, user_id, body, source) -> str` | Persiste une version et retourne son UUID |
| `get_version_by_id(version_id) -> Optional[dict]` | Récupère une version par ID |
| `get_versions_by_message_and_user(message_id, user_id, limit) -> List[dict]` | Liste les versions filtrées |

**Sources possibles :** `suggest`, `create_from_instructions`, `partial_ai_edit`

#### `IndexedRegistry`

Registre de déduplication pour éviter de réindexer les mêmes documents.

| Méthode | Description |
|---|---|
| `is_indexed(user_id, source_id) -> bool` | Vérifie si un document est déjà indexé |
| `mark_indexed(user_id, source_id) -> None` | Marque un document comme indexé |

---

### 3.7 UneekMail

#### `UneekMailClient`

Client HTTP (via `httpx`) pour communiquer avec l'API UneekMail.

| Méthode | Description |
|---|---|
| `list_mails(page, per_page) -> MailListResponse` | Liste les mails avec pagination |
| `get_mail(mail_id) -> MailDetail` | Récupère le détail d'un mail |
| `get_thread(mail_id) -> ThreadResponse` | Récupère le fil de discussion |

Lève `UneekMailClientError` en cas d'erreur de communication.

#### `UneekMailRepositoryImpl`

Implémente `UneekMailRepository` en déléguant au `UneekMailClient`.

---

## 4. Interface

### 4.1 Controllers

Tous les contrôleurs héritent du pattern suivant :
1. Créent un `APIRouter` avec préfixe et tags
2. Définissent les routes dans `_setup_routes()`
3. Valident le header `X-User-Id` quand nécessaire
4. Délèguent au use case correspondant

| Contrôleur | Préfixe | Tags | Endpoints |
|---|---|---|---|
| `MailSuggestControllers` | `/mail` | Mail Suggestion | `POST /suggest`, `GET /versions`, `GET /versions/{id}` |
| `MailCreateFromInstructionsControllers` | `/mail` | Mail Creation | `POST /create-from-instructions` |
| `SelectiveRegenerationControllers` | `/mail` | Selective Regeneration | `POST /regenerate-selection` |
| `LinguisticCorrectionControllers` | `/linguistic-correction` | Linguistic Correction | `POST /` |
| `ContactControllers` | `/contacts` | Contact Extraction | `POST /extract`, `POST /extract-and-save`, `GET /` |
| `VectorIndexControllers` | `/vector` | Vector Indexing | `POST /index`, `POST /search` |
| `AttachmentControllers` | `/attachments` | Attachments | `POST /process` |
| `UneekMailControllers` | `/mails` | UneekMail | `GET /`, `GET /{id}`, `GET /{id}/thread` |

### 4.2 DTOs

Modèles Pydantic pour la validation et la sérialisation.

#### Suggestion de mail

| DTO | Champs |
|---|---|
| `MailSuggestRequest` | `to?`, `subject?`, `current_body?`, `tonalite`, `longueur?`, `message_id?`, `source?` |
| `MailSuggestResponse` | `suggestions: List[str]` |

#### Création de mail

| DTO | Champs |
|---|---|
| `MailCreateFromInstructionsRequest` | `instruction`, `tonalite?`, `longueur?`, `conversation_context?`, `message_id?`, `recipient?` |
| `MailCreateFromInstructionsResponse` | `subject`, `body` |

#### Régénération sélective

| DTO | Champs |
|---|---|
| `SelectiveRegenerationRequest` | `full_text`, `selected_text`, `instruction`, `message_id?` |
| `SelectiveRegenerationResponse` | `revised_text` |

#### Correction linguistique

| DTO | Champs |
|---|---|
| `LinguisticCorrectionRequest` | `text` |
| `LinguisticCorrectionResponse` | `corrected_text` |

#### Contacts

| DTO | Champs |
|---|---|
| `ContactExtraction` | `nom?`, `prenom?`, `adresse?`, `email?`, `telephone?`, `fonction?`, `entreprise?` |
| `ContactSaved` | Hérite `ContactExtraction` + `id`, `user_id`, `created_at?`, `updated_at?` |

#### Index vectoriel

| DTO | Champs |
|---|---|
| `IndexRequest` | `text`, `metadata: Dict` |
| `SearchRequest` | `query`, `limit` |
| `SearchResult` | `content`, `metadata: Dict` |

#### Mails UneekMail

| DTO | Champs |
|---|---|
| `MailListItem` | `id`, `subject`, `sender`, `date`, `snippet?` |
| `MailListResponse` | `mails: List[MailListItem]`, `total?`, `page?`, `per_page?` |
| `MailDetail` | `id`, `subject`, `sender`, `recipients?`, `date`, `body`, `attachments?` |
| `ThreadMessage` | `sender?`, `subject?`, `body`, `date?` |
| `ThreadResponse` | `mail_id`, `thread: List[ThreadMessage]` |

#### Versions de mail

| DTO | Champs |
|---|---|
| `MailVersionItem` | `id`, `body`, `source`, `created_at` |
| `MailVersionDetail` | `id`, `message_id`, `user_id`, `body`, `source`, `created_at` |
| `MailVersionsResponse` | `versions: List[MailVersionItem]` |
