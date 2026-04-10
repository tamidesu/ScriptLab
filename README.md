# 🎬 ScriptLab

**The Collaborative Screenplay Platform with AI Co-Author.**

ScriptLab is a premium workspace designed for screenwriters and creative teams. It combines professional screenplay authoring tools with advanced AI capabilities to help creators maintain story logic, refine character voices, and manage complex narrative structures.

---

## ✨ Key Features

### 🏢 Collaborative Studio
*   **Scene-by-Scene Authoring**: Write and organize your screenplay using standard industry terminology (INT/EXT, Acts, Scene Numbers).
*   **Collaborative Locking**: Prevent simultaneous edits with smart scene locking for teams.
*   **Act Structure Management**: Supports 3-Act, 4-Act, Hero's Journey, and custom structures.
*   **Version Control**: Track every change with immutable scene snapshots and collaborative voting.

### 🤖 AI Co-Author (Powered by Groq)
*   **Character Voice Analyzer**: Analyze character dialogue for consistency, tone, and unique "voice fingerprints."
*   **Story Logic Validation**: AI-driven "story health" scores that flag continuity issues and plot holes.
*   **Pacing Analysis**: Heatmaps and scores determining if your scenes are too dialogue-heavy or lack action.
*   **Dialogue Suggestions**: Context-aware suggestions based on the established voice of the character.

### 📚 Document Intelligence (RAG)
*   **Research Repository**: Upload PDFs, DOCX files, or URLs as reference material.
*   **Contextual Q&A**: Chat with the AI about your research documents to extract facts, style guides, or historical data directly into your studio.
*   **Automatic Summarization**: Instant summaries of complex reference materials.

---

## 🛠️ Technology Stack

### Frontend
- **Framework**: [React](https://reactjs.org/) (Vite)
- **Styling**: [Tailwind CSS](https://tailwindcss.com/)
- **Animations**: [Framer Motion](https://www.framer.com/motion/)
- **Charts**: [Recharts](https://recharts.org/) for pacing and character analytics
- **Icons**: [Lucide React](https://lucide.dev/)

### Backend
- **Framework**: [Django](https://www.djangoproject.com/) & [Django REST Framework](https://www.django-rest-framework.org/)
- **Database**: [PostgreSQL](https://www.postgresql.org/)
- **AI Engine**: [Groq Cloud API](https://groq.com/)
- **Authentication**: JWT (SimpleJWT)
- **API Documentation**: [drf-spectacular](https://github.com/tfranzel/drf-spectacular) (Swagger/OpenAPI)
- **Admin Interface**: [Jazzmin](https://github.com/farridav/django-jazzmin)

---

## 📐 Architecture

ScriptLab follows a decoupled service architecture:

```mermaid
graph TD
    A[React SPA] -->|JWT Auth| B[Django API Gateway]
    B --> C[Core App: Users & Roles]
    B --> D[Screenplay App: Logic & Authoring]
    B --> E[AI App: RAG & Chat]
    D --> F[(PostgreSQL)]
    E --> G[Groq AI API]
    E --> H[Document Parsers: PyMuPDF/Docx]
```

### Backend Apps
- `core`: Handles custom user models, authentication, and platform-wide roles.
- `screenplay`: The domain engine for projects, scenes, characters, and collaboration states.
- `ai`: Manages RAG (Retrieval-Augmented Generation), document chunking, and AI chat sessions.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL

###  Backend Setup

1.  **Clone and Navigate**:
    ```bash
    cd backend
    ```

2.  **Environment Setup**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```

3.  **Environment Variables**:
    Copy `.env.example` to `.env` and fill in your credentials:
    ```bash
    cp .env.example .env
    ```

4.  **Migrations & Superuser**:
    ```bash
    python manage.py makemigrations ai core screenplay
    python manage.py migrate
    python manage.py createsuperuser
    ```

5.  **Run Server**:
    ```bash
    python manage.py runserver
    ```
    Access the API at `http://localhost:8000/api/` and Docs at `http://localhost:8000/api/docs/`.

###  Frontend Setup

1.  **Navigate and Install**:
    ```bash
    cd frontend
    npm install
    ```

2.  **Run Development Server**:
    ```bash
    npm run dev
    ```
    The application will be available at `http://localhost:5173`.

---

## 🐳 Docker Setup

For a containerized environment:

```bash
cd backend
docker-compose up --build
```

---

## ⚙️ Configuration

| Variable | Description | Default |
| :--- | :--- | :--- |
| `SECRET_KEY` | Django secret key | - |
| `DEBUG` | Debug mode | `True` |
| `DB_NAME` | Postgres DB Name | `scriptlab` |
| `GROQ_API_KEY` | Your Groq API Key | - |
| `CORS_ALLOWED_ORIGINS` | Allowed frontend origins | `http://localhost:5173,...` |

---

## 📄 License
Custom License for ScriptLab. All rights reserved.
