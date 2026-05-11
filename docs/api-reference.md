# Référence API

[← Retour à l'index](./index.md)

---

**Base URL :** `/api`
**Documentation interactive :** `http://<host>:<port>/docs` (Swagger UI)

## Authentification

La plupart des endpoints nécessitent un header **`X-User-Id`** pour identifier l'utilisateur. Ce header permet l'isolation des données (contacts, index vectoriel, versions) par utilisateur.

```
X-User-Id: user-123
```

---

## Endpoints

### 1. Suggestion de mail

Génère des suggestions d'email selon la tonalité et la longueur demandées.

**`POST /api/mail/suggest`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Oui | Identifiant de l'utilisateur |

**Corps de la requête :**

```json
{
  "to": "destinataire@exemple.com",
  "subject": "Objet du mail",
  "current_body": "Texte actuel du mail à réécrire",
  "tonalite": "formal",
  "longueur": "moyen",
  "message_id": "msg-456",
  "source": "user"
}
```

| Champ | Type | Requis | Description |
|---|---|---|---|
| `to` | `string` | Non | Adresse du destinataire |
| `subject` | `string` | Non | Objet du mail |
| `current_body` | `string` | Non | Texte saisi par l'utilisateur à réécrire |
| `tonalite` | `string` | Non | Tonalité souhaitée : `style_utilisateur`, `formal`, `informal`, `professional`, `courteous`. Défaut : `style_utilisateur` |
| `longueur` | `string` | Non | Longueur souhaitée : `court`, `moyen`, `long` |
| `message_id` | `string` | Non | ID du message/thread pour lier les versions |
| `source` | `string` | Non | Source de la suggestion : `user` (défaut), `rh` |

**Réponse `200 OK` :**

```json
{
  "suggestions": [
    "Version 1 du mail réécrit...",
    "Version 2 du mail réécrit..."
  ]
}
```

---

### 2. Création de mail depuis instructions

Crée un email complet (sujet + corps) à partir d'une instruction en langage naturel.

**`POST /api/mail/create-from-instructions`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Oui | Identifiant de l'utilisateur |

**Corps de la requête :**

```json
{
  "instruction": "Écrire un mail pour demander un devis pour 50 licences",
  "tonalite": "professional",
  "longueur": "moyen",
  "conversation_context": "Contexte de la conversation précédente...",
  "message_id": "msg-789",
  "recipient": "fournisseur@exemple.com"
}
```

| Champ | Type | Requis | Description |
|---|---|---|---|
| `instruction` | `string` | **Oui** | Instruction décrivant le mail à créer |
| `tonalite` | `string` | Non | Tonalité souhaitée. Défaut : `style_utilisateur` |
| `longueur` | `string` | Non | Longueur souhaitée : `court`, `moyen`, `long` |
| `conversation_context` | `string` | Non | Contexte conversationnel pour guider la rédaction |
| `message_id` | `string` | Non | ID du message pour le versioning |
| `recipient` | `string` | Non | Destinataire du mail |

**Réponse `200 OK` :**

```json
{
  "subject": "Demande de devis - 50 licences",
  "body": "Bonjour,\n\nNous souhaiterions obtenir un devis..."
}
```

---

### 3. Régénération sélective

Modifie une portion sélectionnée d'un texte selon une instruction conversationnelle.

**`POST /api/mail/regenerate-selection`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Non | Identifiant de l'utilisateur (requis pour le versioning) |

**Corps de la requête :**

```json
{
  "full_text": "Bonjour M. Dupont,\n\nJe vous écris pour...\n\nCordialement",
  "selected_text": "Je vous écris pour",
  "instruction": "Rendre cette phrase plus formelle",
  "message_id": "msg-101"
}
```

| Champ | Type | Requis | Description |
|---|---|---|---|
| `full_text` | `string` | **Oui** | Texte complet du mail |
| `selected_text` | `string` | **Oui** | Portion de texte sélectionnée à modifier |
| `instruction` | `string` | **Oui** | Instruction de modification |
| `message_id` | `string` | Non | ID du message pour persister la version |

**Réponse `200 OK` :**

```json
{
  "revised_text": "Bonjour M. Dupont,\n\nJ'ai l'honneur de vous écrire afin de...\n\nCordialement"
}
```

---

### 4. Correction linguistique

Corrige l'orthographe, la grammaire et la syntaxe d'un texte (multilingue).

**`POST /api/linguistic-correction`**

**Corps de la requête :**

```json
{
  "text": "Bonjour, je vous envois ce mail pour vous informé que..."
}
```

| Champ | Type | Requis | Description |
|---|---|---|---|
| `text` | `string` | **Oui** | Texte à corriger |

**Réponse `200 OK` :**

```json
{
  "corrected_text": "Bonjour, je vous envoie ce mail pour vous informer que..."
}
```

---

### 5. Extraction de contacts

#### 5.1 Extraire sans sauvegarder

Extrait les contacts d'un texte sans les persister en base.

**`POST /api/contacts/extract`**

**Corps de la requête :**

```json
{
  "text": "Bonjour Jean Dupont (jean.dupont@acme.com), Directeur Commercial chez ACME..."
}
```

**Réponse `200 OK` :**

```json
[
  {
    "nom": "Dupont",
    "prenom": "Jean",
    "adresse": null,
    "email": "jean.dupont@acme.com",
    "telephone": null,
    "fonction": "Directeur Commercial",
    "entreprise": "ACME"
  }
]
```

#### 5.2 Extraire et sauvegarder

Extrait les contacts et les persiste en base avec déduplication.

**`POST /api/contacts/extract-and-save`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Oui | Identifiant de l'utilisateur |

**Corps de la requête :** Identique à `/extract`.

**Réponse `200 OK` :**

```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "user-123",
    "nom": "Dupont",
    "prenom": "Jean",
    "adresse": null,
    "email": "jean.dupont@acme.com",
    "telephone": null,
    "fonction": "Directeur Commercial",
    "entreprise": "ACME",
    "created_at": "2026-03-13T10:30:00",
    "updated_at": "2026-03-13T10:30:00"
  }
]
```

#### 5.3 Lister les contacts

**`GET /api/contacts`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Oui | Identifiant de l'utilisateur |

**Réponse `200 OK` :** Liste de `ContactSaved` (même structure que ci-dessus).

---

### 6. Indexation vectorielle

#### 6.1 Indexer du texte

Indexe un texte avec ses métadonnées dans l'index vectoriel FAISS de l'utilisateur.

**`POST /api/vector/index`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Oui | Identifiant de l'utilisateur |

**Corps de la requête :**

```json
{
  "text": "Contenu du document à indexer...",
  "metadata": {
    "source": "email",
    "subject": "Réunion projet X"
  }
}
```

| Champ | Type | Requis | Description |
|---|---|---|---|
| `text` | `string` | **Oui** | Texte à indexer |
| `metadata` | `object` | Non | Métadonnées associées (clé-valeur libre) |

**Réponse `200 OK` :**

```json
{
  "status": "indexed"
}
```

**Réponse `503 Service Unavailable` :**

```json
{
  "detail": "Embedding service unavailable. Check MISTRAL_API_KEY and network."
}
```

#### 6.2 Recherche sémantique

Recherche les documents les plus proches sémantiquement d'une requête.

**`POST /api/vector/search`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Oui | Identifiant de l'utilisateur |

**Corps de la requête :**

```json
{
  "query": "devis licences logiciel",
  "limit": 5
}
```

| Champ | Type | Requis | Description |
|---|---|---|---|
| `query` | `string` | **Oui** | Requête de recherche |
| `limit` | `int` | Non | Nombre max de résultats (défaut : 5) |

**Réponse `200 OK` :**

```json
[
  {
    "content": "Extrait du document correspondant...",
    "metadata": {
      "source": "email",
      "subject": "Devis logiciel"
    }
  }
]
```

---

### 7. Traitement de pièces jointes

Upload et traitement d'une pièce jointe (extraction de texte + indexation vectorielle).

**`POST /api/attachments/process`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Oui | Identifiant de l'utilisateur |

**Corps de la requête :** `multipart/form-data`

| Champ | Type | Requis | Description |
|---|---|---|---|
| `file` | `file` | **Oui** | Fichier à traiter (PDF, image, texte, CSV) |
| `metadata` | `string` (JSON) | Non | Métadonnées JSON associées. Défaut : `{}` |

**Formats supportés :**

| Format | Extension | Méthode d'extraction |
|---|---|---|
| PDF | `.pdf` | pypdf (texte) + OCR (images scannées) |
| Image | `.png`, `.jpg`, `.jpeg`, `.tiff`, `.bmp` | OCR via Tesseract |
| Texte | `.txt`, `.csv` | Lecture directe |

**Réponse `200 OK` :**

```json
{
  "status": "indexed",
  "extracted_text": "Contenu extrait du fichier...",
  "filename": "document.pdf"
}
```

---

### 8. Versions de mail

#### 8.1 Lister les versions

Liste toutes les versions générées pour un message et un utilisateur donnés.

**`GET /api/mail/versions`**

**Headers :**

| Header | Requis | Description |
|---|---|---|
| `X-User-Id` | Oui | Identifiant de l'utilisateur |

**Paramètres de requête :**

| Paramètre | Type | Requis | Description |
|---|---|---|---|
| `message_id` | `string` | **Oui** | ID de la conversation |

**Réponse `200 OK` :**

```json
{
  "versions": [
    {
      "id": "v-001",
      "body": "Corps de la version...",
      "source": "suggest",
      "created_at": "2026-03-13T10:30:00"
    }
  ]
}
```

#### 8.2 Détail d'une version

**`GET /api/mail/versions/{version_id}`**

**Réponse `200 OK` :**

```json
{
  "id": "v-001",
  "message_id": "msg-456",
  "user_id": "user-123",
  "body": "Corps de la version...",
  "source": "suggest",
  "created_at": "2026-03-13T10:30:00"
}
```

---

### 9. UneekMail (Messagerie)

#### 9.1 Lister les mails

**`GET /api/mails/`**

**Paramètres de requête :**

| Paramètre | Type | Requis | Défaut | Description |
|---|---|---|---|---|
| `page` | `int` | Non | `1` | Numéro de page (≥ 1) |
| `per_page` | `int` | Non | `20` | Mails par page (1-100) |

**Réponse `200 OK` :**

```json
{
  "mails": [
    {
      "id": "mail-001",
      "subject": "Réunion projet",
      "sender": "alice@exemple.com",
      "date": "2026-03-12T14:30:00",
      "snippet": "Bonjour, je vous confirme la réunion..."
    }
  ],
  "total": 42,
  "page": 1,
  "per_page": 20
}
```

#### 9.2 Détail d'un mail

**`GET /api/mails/{mail_id}`**

**Réponse `200 OK` :**

```json
{
  "id": "mail-001",
  "subject": "Réunion projet",
  "sender": "alice@exemple.com",
  "recipients": ["bob@exemple.com"],
  "date": "2026-03-12T14:30:00",
  "body": "Bonjour Bob,\n\nJe vous confirme...",
  "attachments": []
}
```

#### 9.3 Fil de discussion

**`GET /api/mails/{mail_id}/thread`**

**Réponse `200 OK` :**

```json
{
  "mail_id": "mail-001",
  "thread": [
    {
      "sender": "alice@exemple.com",
      "subject": "Réunion projet",
      "body": "Bonjour Bob...",
      "date": "2026-03-12T14:30:00"
    },
    {
      "sender": "bob@exemple.com",
      "subject": "Re: Réunion projet",
      "body": "Bonjour Alice...",
      "date": "2026-03-12T15:00:00"
    }
  ]
}
```

---

## Codes d'erreur

| Code | Signification | Cas d'usage |
|---|---|---|
| `400` | Bad Request | Header `X-User-Id` manquant, champ requis absent, instruction vide |
| `404` | Not Found | Version ou mail introuvable |
| `502` | Bad Gateway | Erreur de communication avec UneekMail |
| `503` | Service Unavailable | Service d'embedding indisponible (clé API, réseau) |

---

## Endpoint de santé

**`GET /`**

```json
{"message": "Mail Processing API is running"}
```
