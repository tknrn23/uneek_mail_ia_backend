# Installation & Configuration

[← Retour à l'index](./index.md)

---

## Prérequis

| Outil | Version minimale | Utilisation |
|---|---|---|
| Python | 3.11+ | Runtime |
| pip | dernière | Gestionnaire de paquets |
| Tesseract OCR | 5.x | Extraction de texte depuis les images |
| Poppler | dernière | Conversion PDF → images (pour OCR) |
| Docker & Docker Compose | 20+ / 2.x | Déploiement conteneurisé (optionnel) |

---

## Installation locale

### 1. Cloner le dépôt

```bash
git clone <url-du-depot>
cd KOSMO_MAILING
```

### 2. Créer l'environnement virtuel

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements/base.txt
```

Pour le développement (linting, tests, formatage) :

```bash
pip install -r requirements/dev.txt
```

### 4. Configurer les variables d'environnement

Copier le fichier d'exemple et renseigner les valeurs :

```bash
cp .env.example .env
```

Puis éditer `.env` avec les clés API appropriées (voir section [Variables d'environnement](#variables-denvironnement)).

### 5. Lancer le serveur

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8085 --reload
```

L'API est accessible sur `http://localhost:8085`. La documentation Swagger est disponible sur `http://localhost:8085/docs`.

---

## Déploiement Docker

### Build et lancement

```bash
docker compose up --build
```

Cela démarre les services suivants :

| Service | Port | Description |
|---|---|---|
| `kosmo-mailing` | 8080 | API Kosmo Mailing |
| `uneek_mail` | 3000 | Serveur UneekMail (Rails) |
| `uneek_mail_worker` | — | Worker Sidekiq (tâches asynchrones) |
| `db` | 5432 | PostgreSQL (pour UneekMail) |
| `redis` | 6379 | Redis (pour Sidekiq) |

### Persistance des données

Le volume Docker `kosmo_storage` est monté sur `/apps/storage` dans le conteneur pour persister :
- L'index vectoriel FAISS
- Les bases SQLite (contacts, versions, registre)

Pour un bind mount (dossier visible sur l'hôte), décommenter dans `docker-compose.yml` :

```yaml
volumes:
  - ./storage:/apps/storage
```

---

## Variables d'environnement

### Configuration LLM

| Variable | Description | Valeurs possibles | Défaut |
|---|---|---|---|
| `LLM_TYPE` | Fournisseur LLM à utiliser | `groq`, `mistral`, `deepseek`, `openai` | — |
| `GROQ_API_KEY` | Clé API Groq | — | — |
| `GROQ_BASE_URL` | URL de base de l'API Groq | — | `https://api.groq.com/openai/v1` |
| `GROQ_MODEL` | Modèle Groq à utiliser | — | — |
| `MISTRAL_API_KEY` | Clé API Mistral | — | — |
| `MISTRAL_MODEL` | Modèle Mistral à utiliser | — | `codestral-2508` |
| `MISTRAL_TIMEOUT` | Timeout des requêtes Mistral (secondes) | entier | `120` |
| `DEEPSEEK_API_KEY` | Clé API DeepSeek | — | — |
| `DEEPSEEK_MODEL` | Modèle DeepSeek à utiliser | — | `deepseek-chat` |

### Configuration Embeddings

Les embeddings utilisent systématiquement **Mistral AI** (indépendamment du `LLM_TYPE` choisi). La variable `MISTRAL_API_KEY` est donc toujours requise pour l'indexation vectorielle.

### Configuration des chemins de stockage

| Variable | Description | Défaut |
|---|---|---|
| `VECTOR_INDEX_PATH` | Répertoire de stockage FAISS | `storage/vector_index` |
| `INDEXED_REGISTRY_DB_PATH` | Base SQLite du registre d'indexation | `storage/indexed_sources.db` |
| `CONTACTS_DB_PATH` | Base SQLite des contacts | `storage/contacts.db` |
| `MAIL_VERSIONS_DB_PATH` | Base SQLite des versions de mail | `storage/mail_versions.db` |

### Configuration OCR

| Variable | Description | Défaut |
|---|---|---|
| `TESSERACT_CMD` | Chemin vers l'exécutable Tesseract | `tesseract` |
| `POPPLER_PATH` | Chemin vers le répertoire bin de Poppler | `None` (utilise le PATH système) |

### Configuration UneekMail

| Variable | Description | Défaut |
|---|---|---|
| `UNEEK_MAIL_BASE_URL` | URL de base de l'API UneekMail | `http://localhost:3000` |
| `UNEEK_MAIL_API_KEY` | Clé API UneekMail (optionnel) | `None` |

---

## Exemple de fichier `.env`

```env
LLM_TYPE=groq

DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxx

MISTRAL_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxx
MISTRAL_MODEL=codestral-2508

GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GROQ_BASE_URL=https://api.groq.com/openai/v1
GROQ_MODEL=openai/gpt-oss-20b

UNEEK_MAIL_BASE_URL=http://localhost:3000
UNEEK_MAIL_API_KEY=
```

---

## Vérification de l'installation

Une fois le serveur lancé, vérifier que l'API répond :

```bash
curl http://localhost:8085/
```

Réponse attendue :

```json
{"message": "Mail Processing API is running"}
```

La documentation interactive Swagger est disponible à :

```
http://localhost:8085/docs
```
