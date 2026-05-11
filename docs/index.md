# Kosmo Mailing - Documentation Technique

> **Version :** 1.0.0
> **Framework :** FastAPI (Python 3.11)
> **Dernière mise à jour :** Mars 2026

---

## Présentation

**Kosmo Mailing** est un micro-service d'assistance intelligente à la rédaction d'emails. Il s'appuie sur des modèles de langage (LLM) pour proposer, corriger et enrichir les emails professionnels des utilisateurs, tout en gérant l'extraction de contacts, l'indexation vectorielle de documents et l'intégration avec le système de messagerie UneekMail.

### Fonctionnalités principales

| Fonctionnalité | Description |
|---|---|
| **Suggestion de mail** | Génération de versions d'email selon une tonalité et longueur paramétrables |
| **Création depuis instructions** | Rédaction complète d'un email à partir d'une instruction en langage naturel |
| **Régénération sélective** | Modification ciblée d'une portion de texte sélectionnée dans un email |
| **Correction linguistique** | Correction automatique d'orthographe, grammaire et syntaxe (multilingue) |
| **Extraction de contacts** | Identification et extraction des contacts depuis les conversations email |
| **Indexation vectorielle** | Indexation et recherche sémantique dans les documents et emails (FAISS + Mistral) |
| **Traitement de pièces jointes** | Extraction de texte depuis PDF, images (OCR) et fichiers texte |
| **Intégration UneekMail** | Connexion à l'API UneekMail pour la récupération des mails et fils de discussion |

---

## Table des matières

1. [Architecture](./architecture.md) — Architecture en couches, diagramme des composants, flux de données
2. [Installation & Configuration](./installation.md) — Prérequis, variables d'environnement, lancement local et Docker
3. [Référence API](./api-reference.md) — Endpoints REST, schémas de requête/réponse, codes d'erreur
4. [Modules techniques](./modules.md) — Documentation détaillée de chaque module applicatif
5. [Guide d'intégration Frontend](./frontend-integration.md) — Flux d'intégration, exemples de code, UI attendue

---

## Stack technologique

| Composant | Technologie |
|---|---|
| Framework web | FastAPI 0.109.2 |
| Serveur ASGI | Uvicorn 0.27.0 |
| Validation | Pydantic 2.6.4 |
| LLM (au choix) | Groq, Mistral, DeepSeek (OpenAI-compatible) |
| Embeddings | Mistral AI (via LangChain) |
| Index vectoriel | FAISS (faiss-cpu) |
| OCR | Tesseract (pytesseract) + Poppler (pdf2image) |
| Persistance | SQLite (contacts, versions, registre d'indexation) |
| Client HTTP | httpx |
| Conteneurisation | Docker / Docker Compose |

---

## Arborescence du projet

```
KOSMO_MAILING/
├── app/
│   ├── main.py                          # Point d'entrée FastAPI
│   ├── core/
│   │   └── config.py                    # Configuration (Settings)
│   ├── domain/
│   │   ├── entities/                    # Entités métier
│   │   ├── repositories/               # Interfaces (contrats)
│   │   └── usecases/                   # Cas d'utilisation
│   ├── infrastructure/
│   │   ├── ai/
│   │   │   ├── models/                 # Adaptateurs LLM
│   │   │   ├── prompts/               # Templates de prompts
│   │   │   ├── services/             # Services IA
│   │   │   └── vector_store/         # Store FAISS
│   │   ├── persistence/              # Repositories SQLite
│   │   └── uneek_mail/              # Client UneekMail
│   └── interface/
│       └── api/
│           ├── controllers/          # Contrôleurs REST
│           └── dto/                  # Objets de transfert
├── docs/                             # Documentation (ce dossier)
├── requirements/
│   ├── base.txt                      # Dépendances production
│   └── dev.txt                       # Dépendances développement
├── docker-compose.yml
├── Dockerfile
└── Makefile
```
