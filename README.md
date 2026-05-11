# uneek_mail_ia_backend
AI Assistant API for Uneek Mail And Uneek Message Editor

# KOSMO MAILING

Service backend de traitement des mails (reformulation, extraction contacts, classification, indexation vectorielle, chat mail). API REST FastAPI.

## Prérequis

- **Python 3.11**
- Fichier `**.env`** (voir section Configuration)

## Configuration

Copier l’exemple et renseigner les variables (clés API LLM, etc.) :

```bash
cp .env.example .env
```

Éditer `.env` et définir au minimum :

- `LLM_TYPE` : `groq`, `mistral` ou `deepseek`
- La clé API correspondante : `GROQ_API_KEY`, `MISTRAL_API_KEY` ou `DEEPSEEK_API_KEY`
- Pour l’indexation vectorielle (recherche sémantique) : `MISTRAL_API_KEY` (embeddings Mistral)

Variables optionnelles :

- `VECTOR_INDEX_PATH` : répertoire des index FAISS (défaut : `storage/vector_index`)
- `INDEXED_REGISTRY_DB_PATH` : fichier SQLite du registre de déduplication (défaut : `storage/indexed_sources.db`)

## Lancer l’application

### Option 1 : Environnement virtuel (Linux / WSL / macOS)

```bash
# À la racine du projet KOSMO_MAILING
python3 -m venv .venv
source .venv/bin/activate   # Linux/macOS/WSL
# Windows PowerShell : .venv\Scripts\Activate.ps1

pip install -r requirements/dev.txt
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

Avec le Makefile (Linux/WSL/macOS) :

```bash
make env
make install-dev
make start
```

### Option 2 : Windows (PowerShell)

```powershell
cd D:\works\Kosmo\codes\KOSMO_MAILING
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements\dev.txt
uvicorn app.main:app --host 0.0.0.0 --port 8085 --reload
```

### Option 3 : Docker

**Recommandé : Docker Compose** (persiste les données dans un volume) :

```bash
# Depuis la racine KOSMO_MAILING (créer .env avant)
docker compose up --build
```

Le dossier `storage` (index vectoriel par utilisateur + registre de déduplication) est monté en volume. Pour utiliser un dossier local sur l’hôte à la place du volume nommé, éditer `docker-compose.yml` et utiliser :

```yaml
volumes:
  - ./storage:/apps/storage
```

**Image seule :**

```bash
docker build -t kosmo-mailing .
docker run -p 8085:8085 -v kosmo_storage:/apps/storage --env-file .env kosmo-mailing
```

En arrière-plan :

```bash
docker run -d -p 8080:8080 -v kosmo_storage:/apps/storage --name kosmo-mailing --env-file .env kosmo-mailing
```

## Stockage et persistance

Le répertoire `**storage/**` contient :

- `**storage/vector_index/<user_id>/**` : index FAISS par utilisateur (recherche sémantique).
- `**storage/indexed_sources.db**` : base SQLite des `(user_id, source_id)` déjà indexés (évite les doublons).
- `**storage/contacts.db**` : base SQLite des contacts extraits des conversations, dédupliqués par utilisateur (email ou nom+prénom).

En Docker, monter ce répertoire (ou un volume) sur `/apps/storage` pour conserver les données entre redémarrages.

## API : index vectoriel et utilisateur

Les endpoints d’indexation et de recherche vectorielle, ainsi que le traitement des pièces jointes, sont **par utilisateur**. Chaque requête doit envoyer l’identifiant utilisateur en **header** :


| Header      | Obligatoire | Description                         |
| ----------- | ----------- | ----------------------------------- |
| `X-User-Id` | Oui         | Identifiant utilisateur (ex. UUID). |


- **POST /api/vector/index** : indexer un texte (body : `text`, `metadata`). Optionnel dans `metadata` : `source_id` pour éviter d’indexer deux fois la même conversation/document.
- **POST /api/vector/search** : recherche sémantique dans l’index de l’utilisateur.
- **POST /api/attachments/process** : extraire le texte d’une pièce jointe et l’indexer pour l’utilisateur ; déduplication via `source_id` ou `mail_id` dans les métadonnées.

Sans `X-User-Id`, ces endpoints renvoient **400**.

### Contacts (extraction et base dédupliquée)

- **POST /api/contacts/extract** : extraire tous les contacts d’un texte (body : `text`). Retourne une liste sans persistance.
- **POST /api/contacts/extract-and-save** : extraire puis enregistrer en base avec déduplication (header **X-User-Id** requis). Doublons évités par `user_id` + email, ou à défaut `user_id` + nom + prénom. Retourne la liste des contacts enregistrés (avec `id`, `created_at`).
- **GET /api/contacts** : lister les contacts de l’utilisateur (header **X-User-Id** requis).

## Interface de test

- **Page Part1** (mails mock, indexation, PJ, recherche) : [http://localhost:8080/tests/part1_assistant_ui.html](http://localhost:8080/tests/part1_assistant_ui.html)  
Renseigner le **User ID** (ex. UUID de test) dans la barre du haut ; il est envoyé en header pour tous les appels.

## Vérification

- **Santé** : [http://localhost:8080/](http://localhost:8080/) → `{"message": "Mail Processing API is running"}`
- **Documentation API** : [http://localhost:8080/docs](http://localhost:8080/docs) (Swagger UI)

## Port

L’API écoute sur le **port 8080** par défaut.
