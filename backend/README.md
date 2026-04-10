# ScriptLab — Backend

A production-ready Django backend for **ScriptLab**, a collaborative screenplay writing platform with an AI co-author. Writers draft scenes, the AI analyzes character voice consistency, flags story logic gaps, and suggests sharper dialogue — all in real time.

---

## Table of Contents

- [Product Overview](#product-overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Environment Variables](#environment-variables)
- [API Overview](#api-overview)
- [AI Features](#ai-features)
- [User Roles](#user-roles)
- [Data Models](#data-models)
- [Running Tests & Checks](#running-tests--checks)
- [Admin Panel](#admin-panel)
- [API Documentation](#api-documentation)

---

## Product Overview

ScriptLab is a creative coworking platform for screenwriters. Multiple writers work on the same screenplay simultaneously — each owning their own scenes while an AI co-author watches the whole story:

- Suggests alternative dialogue lines in a character's established voice
- Checks character consistency across scenes written by different authors
- Analyzes act pacing and flags momentum collapses
- Validates story logic: unresolved subplots, timeline errors, arc contradictions
- Answers questions about uploaded reference scripts via a full RAG pipeline

**The North Star AI Moment:** A writer finishes a dialogue block, clicks "Check Character Voice", and receives a consistency score, a list of flagged lines, and three alternative suggestions per line — each in the character's voice — with one-click replace buttons directly in the chat.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | Django 4.2.11 |
| API | Django REST Framework 3.15.1 |
| Auth | JWT via `djangorestframework-simplejwt` |
| Database | PostgreSQL 15 |
| AI / LLM | Groq API — `llama-3.1-8b-instant` |
| RAG | Custom TF-IDF + Groq semantic re-ranking (no embedding API) |
| PDF parsing | PyMuPDF (fitz) |
| DOCX parsing | python-docx |
| Config | python-decouple |
| API Docs | drf-spectacular (Swagger + ReDoc) |
| Admin | django-jazzmin |
| Containerization | Docker Compose (PostgreSQL) |

---

## Project Structure

```
backend/
├── manage.py
├── requirements.txt
├── docker-compose.yml
├── .env.example
└── scriptlab/
    ├── config/
    │   ├── settings.py          # All settings, JWT, CORS, Jazzmin
    │   ├── urls.py              # Root URL routing
    │   └── wsgi.py
    │
    ├── core/                    # Custom user model & auth
    │   ├── models.py            # CustomUser (email auth, 4 roles)
    │   ├── serializers.py       # Registration, profile, Me
    │   ├── views.py             # Register, Me, Onboarding, ChangePassword
    │   ├── permissions.py       # IsScreenwriter, IsEditor, IsProducer, IsCollaborator
    │   └── admin.py
    │
    ├── screenplay/              # Core domain models
    │   ├── models.py            # Screenplay, Character, Scene, SceneVersion,
    │   │                        # SceneNote, CollaboratorRole
    │   ├── serializers.py       # Full serializer suite with validation
    │   ├── views.py             # ViewSets with all custom actions
    │   └── admin.py
    │
    └── ai/                      # AI Co-Author engine
        ├── models.py            # Document, DocumentChunk, ChatSession, ChatMessage
        ├── groq_client.py       # Groq API wrapper — retry, fallback, token budget
        ├── parser.py            # Document parser — PDF, DOCX, plaintext
        ├── rag_engine.py        # TF-IDF index → retrieval → Groq re-ranking → citations
        ├── context_assembler.py # Multi-source context builder (2500 token cap)
        ├── domain_assistant.py  # Intent classifier, chat handler, voice check
        ├── smart_features.py    # Story logic, pacing, dialogue alternatives
        ├── signals.py           # Ambient AI post_save triggers
        ├── serializers.py
        ├── views.py
        └── admin.py
```

---

## Quick Start

### 1. Clone and enter the directory

```bash
cd backend
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and fill in all values — especially `SECRET_KEY` and `GROQ_API_KEY`:

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
DB_NAME=scriptlab
DB_USER=scriptlab_user
DB_PASSWORD=scriptlab_pass
DB_HOST=localhost
DB_PORT=5420
GROQ_API_KEY=your-groq-api-key
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
```

Get a free Groq API key at [console.groq.com](https://console.groq.com).

### 5. Start PostgreSQL

```bash
docker-compose up -d
```

This starts PostgreSQL on port **5420** (as configured in `docker-compose.yml`).

### 6. Run migrations

```bash
python manage.py makemigrations core screenplay ai
python manage.py migrate
```

### 7. Create a superuser

```bash
python manage.py createsuperuser
```

### 8. Run the development server

```bash
python manage.py runserver
```

The API is now live at `http://localhost:8000`.

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | Yes | Django secret key |
| `DEBUG` | No | `True` for development (default: `False`) |
| `DB_NAME` | Yes | PostgreSQL database name |
| `DB_USER` | Yes | PostgreSQL username |
| `DB_PASSWORD` | Yes | PostgreSQL password |
| `DB_HOST` | Yes | PostgreSQL host (default: `localhost`) |
| `DB_PORT` | Yes | PostgreSQL port (default: `5420` in docker-compose) |
| `GROQ_API_KEY` | Yes | API key for Groq LLM |
| `CORS_ALLOWED_ORIGINS` | Yes | Comma-separated list of allowed frontend origins |
| `ALLOWED_HOSTS` | No | Comma-separated allowed hosts (default: `localhost,127.0.0.1`) |

---

## API Overview

All endpoints return a consistent envelope:

```json
{
  "success": true,
  "data": {},
  "message": "Human-readable status",
  "meta": {}
}
```

All AI endpoints additionally include:

```json
{
  "ai_meta": {
    "intent": "voice_check",
    "tokens_used": 312,
    "source_count": 3
  }
}
```

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/auth/register/` | Register new user, returns JWT tokens |
| `POST` | `/api/auth/token/` | Obtain JWT access + refresh tokens |
| `POST` | `/api/auth/token/refresh/` | Refresh access token |
| `GET` | `/api/auth/me/` | Get current user profile |
| `PATCH` | `/api/auth/me/` | Update profile |
| `POST` | `/api/auth/onboarding-complete/` | Mark onboarding complete |
| `POST` | `/api/auth/change-password/` | Change password, rotates tokens |

All protected endpoints require:
```
Authorization: Bearer <access_token>
```

### Screenplay (Domain)

| Method | Endpoint | Description |
|---|---|---|
| `GET/POST` | `/api/screenplay/screenplays/` | List owned + collaborated screenplays / Create |
| `GET/PATCH/DELETE` | `/api/screenplay/screenplays/{id}/` | Retrieve / Update / Delete |
| `GET/POST` | `/api/screenplay/screenplays/{id}/collaborators/` | List / Add collaborators |
| `GET` | `/api/screenplay/screenplays/{id}/scenes/` | All scenes (filterable by act, status, type) |
| `GET` | `/api/screenplay/screenplays/{id}/characters/` | All characters |
| `GET` | `/api/screenplay/screenplays/{id}/story-health/` | AI story health from metadata |
| `GET/POST` | `/api/screenplay/characters/` | List / Create characters |
| `GET/PATCH/DELETE` | `/api/screenplay/characters/{id}/` | Retrieve / Update / Delete |
| `POST` | `/api/screenplay/characters/{id}/voice-check/` | AI voice consistency check |
| `GET` | `/api/screenplay/characters/{id}/arc/` | All scenes with this character in order |
| `GET/POST` | `/api/screenplay/scenes/` | List / Create scenes |
| `GET/PATCH/DELETE` | `/api/screenplay/scenes/{id}/` | Retrieve / Update / Delete |
| `GET` | `/api/screenplay/scenes/{id}/versions/` | Scene version history |
| `POST` | `/api/screenplay/scenes/{id}/promote-version/` | Promote version to canonical |
| `POST` | `/api/screenplay/scenes/{id}/lock/` | Lock scene for exclusive editing |
| `POST` | `/api/screenplay/scenes/{id}/unlock/` | Release editing lock |
| `GET/POST` | `/api/screenplay/scenes/{id}/notes/` | List / Add scene notes |
| `DELETE` | `/api/screenplay/collaborator-roles/{id}/` | Remove a collaborator |

Query parameters for list endpoints:

- `?search=` — full-text search
- `?ordering=` — e.g. `?ordering=-updated_at`
- `?status=` — filter by status value
- `?genre=` / `?act=` / `?scene_type=` / `?role_type=` — domain filters
- `?page=` / `?page_size=` — pagination (default: 20 per page)

### AI Features

| Method | Endpoint | Description |
|---|---|---|
| `GET/POST` | `/api/ai/documents/` | List / Upload reference document |
| `GET/DELETE` | `/api/ai/documents/{id}/` | Retrieve / Delete document |
| `POST` | `/api/ai/documents/{id}/analyze/` | Run full AI analysis on document |
| `GET` | `/api/ai/documents/{id}/chunks/` | List all RAG chunks |
| `GET` | `/api/ai/documents/{doc_id}/chunks/{chunk_id}/` | Get specific chunk (for scroll_to_chunk) |
| `GET/POST` | `/api/ai/sessions/` | List / Create chat sessions |
| `GET/DELETE` | `/api/ai/sessions/{id}/` | Retrieve / Delete session |
| `GET` | `/api/ai/sessions/{id}/messages/` | List all messages in session |
| `POST` | `/api/ai/sessions/{id}/chat/` | Send message, get AI response |
| `POST` | `/api/ai/sessions/{id}/voice-check/` | Voice check within a session |
| `POST` | `/api/ai/voice-check/` | Standalone character voice check |
| `POST` | `/api/ai/story-logic/` | Full screenplay continuity analysis |
| `POST` | `/api/ai/pacing/` | Per-act pacing analysis |
| `POST` | `/api/ai/dialogue-alternatives/` | Generate 3 alternatives for a dialogue line |
| `POST` | `/api/ai/reports/` | Generate professional report (screenplay / character / scene) |

---

## AI Features

### RAG Pipeline (3-Stage)

Used for document Q&A sessions (`session_type: "document_qa"`):

1. **TF-IDF Lexical Retrieval** — builds a full TF-IDF index with bigram bonuses across all document chunks; retrieves top 8 candidates per query
2. **Groq Semantic Re-ranking** — sends candidates to `llama-3.1-8b-instant` for relevance judgment, returns top 3
3. **Citation Assembly** — injects `[1]`, `[2]`, `[3]` inline markers into the answer where sentences match source chunks

No embedding API required. Works entirely on TF-IDF + Groq.

### Intent Classification

Every chat message is classified before the Groq call:

| Intent | Keywords | Temperature | Chain-of-Thought |
|---|---|---|---|
| `summarize` | summarize, overview, tldr, recap | 0.2 | No |
| `retrieve` | find, show, list, give me | 0.3 | No |
| `analyze` | analyze, compare, pacing, structure | 0.5 | Yes |
| `create` | create, draft, write, generate | 0.7 | No |
| `recommend` | suggest, improve, rewrite | 0.6 | Yes |
| `voice_check` | character voice, sound like, consistent | 0.3 | No |
| `ask_document` | in the document, according to, section | 0.3 | No |
| `default` | — | 0.6 | No |

### Action Buttons

AI responses can include `action_buttons` — structured payloads the frontend renders as clickable buttons inside the chat message:

```json
{
  "action_buttons": [
    {
      "label": "Use: \"Maybe not today.\"",
      "action_type": "replace_dialogue",
      "endpoint": "/api/screenplay/scenes/42/",
      "method": "PATCH",
      "payload": {
        "replace_line": "Perhaps not today.",
        "with_line": "Maybe not today."
      },
      "confirm_required": false
    },
    {
      "label": "View Character Arc",
      "action_type": "navigate",
      "endpoint": "/api/screenplay/characters/7/arc/",
      "method": "GET",
      "payload": {},
      "confirm_required": false
    }
  ]
}
```

**All `action_type` values:**

| `action_type` | Frontend behavior |
|---|---|
| `replace_dialogue` | PATCH scene to swap a dialogue line |
| `create_entity` | POST to create a new entity from AI-generated fields |
| `open_form_prefilled` | Open creation form with AI-generated field values |
| `patch_entity` | PATCH an entity with AI-recommended changes |
| `navigate` | Navigate to a different view |
| `scroll_to_chunk` | Scroll/highlight a specific document chunk |

### Ambient AI (Signals)

These fire automatically on every save — never blocking the save operation:

| Trigger | What happens |
|---|---|
| `Scene` saved | Generates 2-sentence AI summary → `scene.ai_summary` |
| `Character` saved with voice/backstory | Builds voice fingerprint → `character.ai_metadata` |
| `Screenplay` saved with logline | Generates story summary → `screenplay.ai_summary` |
| `Document` created (pending) | Runs parse → TF-IDF index → AI analysis → `parse_status: "ready"` |
| `ChatMessage` created | Updates `session.context_metadata` token count |

### Token Budget

Every Groq call is capped at **2500 tokens** total:

| Source | Budget |
|---|---|
| System prompt | 300 |
| DB context (screenplay workspace) | 500 |
| RAG chunks | 700 |
| Conversation history | 700 |
| User message | 200 |
| **Total** | **≤ 2500** |

If over budget, the assembler trims in this order: RAG chunks → DB context → conversation history. System prompt and user message are never cut.

---

## User Roles

| Role | Value (API) | Permissions |
|---|---|---|
| Screenwriter | `screenwriter` | Full CRUD on own screenplays, scenes, characters. Can add collaborators. |
| Co-Author | `co_author` | Can create and edit scenes in screenplays they are invited to. |
| Editor | `editor` | Can read all content, add notes, promote scene versions. Cannot create scenes. |
| Producer | `producer` | Read-only access to all screenplay content and AI reports. |

Role is stored in the JWT payload as `role` and in the user object returned by `/api/auth/me/`.

Collaborative access per screenplay is further controlled by `CollaboratorRole` (through model), which records what role a specific user has on a specific screenplay.

---

## Data Models

### CustomUser
Email-based auth. `USERNAME_FIELD = "email"`. Fields: `email`, `role`, `avatar`, `bio`, `onboarded`, `created_at`.

### Screenplay
The primary creative entity. Statuses: `development → first_draft → revision → polish → locked`. Has `ai_summary` (auto-generated story overview) and `ai_metadata` (story health score, issue list from logic analysis).

### Character
Belongs to a Screenplay. Holds `voice_description` — the human-written voice profile that the AI uses as the source of truth for consistency checks. `ai_metadata` contains the AI-generated voice fingerprint: `vocabulary_level`, `sentence_style`, `verbal_tics`, `avoid_words`, `sample_lines`.

### Scene
Belongs to a Screenplay. Has a `locked_by` FK for collaborative editing locks — a scene locked by one writer cannot be edited by another until unlocked. On every content save, a `SceneVersion` snapshot is auto-created. `ai_metadata` holds `pacing_score`, `dialogue_ratio`, `character_consistency`.

### SceneVersion
Immutable snapshot of a Scene. Has `votes` (collaborator voting) and `is_canonical` (the accepted version). Promoting a version to canonical replaces the Scene's live content.

### SceneNote
Typed annotations (structural / dialogue / character / pacing / continuity / general) attached to a Scene. Have a `resolved` boolean.

### Document
Uploaded reference material (PDF, DOCX, plain text). Parsed asynchronously on upload. `parse_status` moves through `pending → processing → ready / failed`. Once `ready`, the document can be used as a RAG source in `document_qa` sessions.

### ChatSession
A conversation context. `session_type` controls what the AI has access to:
- `general` — no special context
- `document_qa` — RAG over `pinned_document`
- `screenplay_assistant` — DB context from linked `screenplay`
- `character_coach` — character voice coaching mode

### ChatMessage
Stores both user and assistant messages. Assistant messages carry `sources_used` (RAG citations) and `action_buttons`.

---

## Running Tests & Checks

```bash
# System integrity check
python manage.py check

# Check for missing migrations
python manage.py makemigrations --check

# Run Django shell
python manage.py shell
```

---

## Admin Panel

Available at `http://localhost:8000/admin/` after creating a superuser.

Built with **django-jazzmin** (dark navy / gold theme). Includes:

- Full CRUD for all models
- CustomUser management with role filtering
- Document parse status monitoring
- Chat session and message inspection
- Scene version history

---

## API Documentation

Interactive Swagger UI and ReDoc are auto-generated by `drf-spectacular`:

| URL | Interface |
|---|---|
| `http://localhost:8000/api/docs/` | Swagger UI (interactive) |
| `http://localhost:8000/api/redoc/` | ReDoc (readable) |
| `http://localhost:8000/api/schema/` | Raw OpenAPI schema (JSON/YAML) |
