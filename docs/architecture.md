# Architecture

[← Retour à l'index](./index.md)

---

## Vue d'ensemble

Kosmo Mailing adopte une **architecture en couches** (Clean Architecture) qui sépare clairement les responsabilités :

```
┌─────────────────────────────────────────────────────────────┐
│                      INTERFACE                               │
│  Controllers (REST)  ←→  DTOs (Pydantic)                    │
├─────────────────────────────────────────────────────────────┤
│                       DOMAIN                                 │
│  Use Cases  ←→  Repository Interfaces  ←→  Entities         │
├─────────────────────────────────────────────────────────────┤
│                   INFRASTRUCTURE                             │
│  AI Services / Models / Prompts / Vector Store               │
│  Persistence (SQLite)                                        │
│  UneekMail Client (HTTP)                                     │
└─────────────────────────────────────────────────────────────┘
```

---

## Couches applicatives

### 1. Interface (`app/interface/`)

Couche d'exposition HTTP. Elle ne contient aucune logique métier.

- **Controllers** : Définissent les routes FastAPI, valident les headers (ex. `X-User-Id`), et délèguent aux use cases.
- **DTOs** : Modèles Pydantic pour la sérialisation/désérialisation des requêtes et réponses JSON.

### 2. Domain (`app/domain/`)

Couche métier pure, sans dépendance vers l'infrastructure.

- **Entities** : Objets métier simples (ex. `HistoryLLM` pour l'historique de conversation LLM).
- **Repositories** : Interfaces abstraites (ABC) définissant les contrats d'accès aux données et services externes.
- **Use Cases** : Orchestrent la logique métier en combinant repositories et services.

### 3. Infrastructure (`app/infrastructure/`)

Implémentations concrètes des contrats définis dans le domain.

- **AI** : Services d'intelligence artificielle (LLM, embeddings, prompts, index vectoriel).
- **Persistence** : Stockage SQLite (contacts, versions de mail, registre d'indexation).
- **UneekMail** : Client HTTP pour l'API de messagerie UneekMail.

### 4. Core (`app/core/`)

Configuration transversale de l'application (variables d'environnement, chemins de stockage).

---

## Diagramme des composants

```
                          ┌──────────────┐
                          │   Client     │
                          │  (Frontend)  │
                          └──────┬───────┘
                                 │ HTTP/REST
                                 ▼
                    ┌────────────────────────┐
                    │    FastAPI (main.py)    │
                    │    Prefix: /api         │
                    └────────────┬───────────┘
                                 │
            ┌────────────────────┼────────────────────┐
            │                    │                     │
    ┌───────▼───────┐  ┌────────▼────────┐  ┌────────▼────────┐
    │  Mail          │  │  Contact        │  │  Vector/        │
    │  Controllers   │  │  Controllers    │  │  Attachment      │
    │  - suggest     │  │  - extract      │  │  Controllers     │
    │  - create      │  │  - save         │  │  - index         │
    │  - regenerate  │  │  - list         │  │  - search        │
    │  - correct     │  │                 │  │  - process PJ    │
    └───────┬───────┘  └────────┬────────┘  └────────┬────────┘
            │                    │                     │
    ┌───────▼───────┐  ┌────────▼────────┐  ┌────────▼────────┐
    │  Use Cases     │  │  Use Cases      │  │  Use Cases       │
    └───────┬───────┘  └────────┬────────┘  └────────┬────────┘
            │                    │                     │
    ┌───────▼────────────────────▼─────────────────────▼──────┐
    │                    INFRASTRUCTURE                        │
    │                                                          │
    │  ┌──────────┐  ┌──────────┐  ┌───────────┐  ┌────────┐ │
    │  │ LLM      │  │ FAISS    │  │ SQLite    │  │ Uneek  │ │
    │  │ Models   │  │ Vector   │  │ (contacts,│  │ Mail   │ │
    │  │ (Groq,   │  │ Store    │  │  versions,│  │ Client │ │
    │  │  Mistral,│  │          │  │  registry)│  │ (HTTP) │ │
    │  │  DeepSeek│  │          │  │           │  │        │ │
    │  │  OpenAI) │  │          │  │           │  │        │ │
    │  └──────────┘  └──────────┘  └───────────┘  └────────┘ │
    └─────────────────────────────────────────────────────────┘
```

---

## Flux de données principaux

### Suggestion de mail

```
Client  →  POST /api/mail/suggest  (X-User-Id, body JSON)
        →  MailSuggestControllers
        →  MailSuggestionUseCase.execute()
        →  MailSuggestionService.suggest()
            ├── Résumé de conversation (prompt mail_conversation_summary + LLM)
            ├── Recherche vectorielle du style utilisateur (FAISS)
            ├── Génération des suggestions (prompt mail_suggestion + LLM)
            └── Sauvegarde de la version (SQLite mail_versions)
        ←  MailSuggestResponse { suggestions: [...] }
```

### Création de mail depuis instructions

```
Client  →  POST /api/mail/create-from-instructions  (X-User-Id, body JSON)
        →  MailCreateFromInstructionsControllers
        →  MailCreateFromInstructionsUseCase.execute()
        →  MailCreateFromInstructionsService.create()
            ├── Recherche vectorielle du style utilisateur (FAISS)
            ├── Génération sujet + corps (prompt mail_create_from_instructions + LLM)
            └── Sauvegarde de la version (SQLite mail_versions)
        ←  MailCreateFromInstructionsResponse { subject, body }
```

### Extraction de contacts

```
Client  →  POST /api/contacts/extract-and-save  (X-User-Id, body JSON)
        →  ContactControllers
        →  ExtractContactUseCase.execute()
        →  ContactExtractionService.extract_contacts()
            └── Extraction via LLM (prompt contact_extraction)
        →  ContactRepository.upsert() (SQLite avec déduplication)
        ←  List[ContactSaved]
```

### Traitement de pièce jointe

```
Client  →  POST /api/attachments/process  (X-User-Id, multipart/form-data)
        →  AttachmentControllers
        →  ProcessAttachmentUseCase.process_and_index()
            ├── AttachmentProcessorService.extract_text() (PDF/Image/Texte)
            └── VectorIndexUseCase.index_text() (FAISS + Mistral embeddings)
        ←  { status, extracted_text, ... }
```

---

## Injection de dépendances

L'injection est réalisée de manière explicite dans `main_controllers.py` :

1. Les **services d'infrastructure** sont instanciés avec leurs dépendances (settings, embedding service, etc.)
2. Les **use cases** reçoivent les services en constructeur
3. Les **controllers** reçoivent les use cases et exposent les routes via un `APIRouter`
4. Tous les routers sont agrégés dans un router principal monté sous `/api`

---

## Stockage des données

| Donnée | Type | Chemin par défaut |
|---|---|---|
| Index vectoriel FAISS | Fichiers binaires (par user_id) | `storage/vector_index/` |
| Registre d'indexation | SQLite | `storage/indexed_sources.db` |
| Base de contacts | SQLite | `storage/contacts.db` |
| Versions de mails | SQLite | `storage/mail_versions.db` |

Toutes les données sont isolées par `user_id` pour garantir la séparation multi-utilisateurs.

---

## Multi-modèles LLM

Le système supporte plusieurs fournisseurs LLM via une factory (`LLMModelFactory`) :

| `LLM_TYPE` | Fournisseur | Modèle par défaut |
|---|---|---|
| `groq` | Groq | Configurable via `GROQ_MODEL` |
| `mistral` | Mistral AI | Configurable via `MISTRAL_MODEL` |
| `deepseek` | DeepSeek | Configurable via `DEEPSEEK_MODEL` |
| `openai` | OpenAI (compatible) | Configurable via les settings LangChain |

Le choix du modèle est défini par la variable d'environnement `LLM_TYPE`.
