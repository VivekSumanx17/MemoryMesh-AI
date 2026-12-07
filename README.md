# MemoryMesh AI

## Live Demo

Experience MemoryMesh AI directly without creating an account or entering a password.

**Live Application:** https://memory-mesh-ai.vercel.app/

### How to Access

1. Open the live application.
2. Click **Try Live Demo**.
3. Explore the MemoryMesh AI dashboard and its features.

### Available Demo Features

- AI-powered knowledge extraction using Gemini
- Intelligent conflict detection and resolution
- Temporal reasoning and historical memory retrieval
- Interactive knowledge graph
- Semantic search
- AI assistant with evidence-based answers and citations
- Confidence scoring and source management

### Demo Security

- Passwordless guest access
- Separate demo backend and database
- Password-protected owner workspace
- Request rate limiting
- No access to private owner records

The public demo uses a shared, temporary database. Please use synthetic data only.

### Validation

All 15 live demonstration functionality tests passed successfully.

### Conflict-Aware Long-Term AI Memory Engine

MemoryMesh AI is an intelligent memory management system designed to extract, store, validate, resolve, and retrieve knowledge while maintaining its historical context and reliability.

Unlike traditional AI memory systems that simply overwrite existing information, MemoryMesh AI detects contradictions, evaluates evidence, preserves historical knowledge, and prevents unreliable information from contaminating trusted memory.

## Key Features

- **AI Knowledge Extraction:** Converts unstructured text into structured memories using Google Gemini.
- **Conflict Detection:** Identifies duplicate, contradictory, outdated, and invalid information.
- **Intelligent Conflict Resolution:** Accepts, merges, updates, disputes, rejects, or quarantines memories.
- **Temporal Reasoning:** Retrieves knowledge based on specific points in time.
- **Confidence Scoring:** Evaluates knowledge reliability using source credibility and supporting evidence.
- **Knowledge Graph:** Visualizes entities, memories, sources, and relationships.
- **Hybrid Search:** Supports keyword and semantic knowledge retrieval with local fallback.
- **AI Memory Assistant:** Generates grounded answers with memory citations and confidence scores.
- **Interactive Dashboard:** Provides memory management, analytics, timelines, conflict monitoring, and graph visualization.
- **Audit Logging:** Preserves conflict-resolution decisions and supporting evidence.

## Real-World Example

Consider an enterprise maintaining information about its production servers.

1. An administrator reports that Server A uses Python 3.10.
2. A trusted deployment report confirms an upgrade to Python 3.12.
3. MemoryMesh AI preserves Python 3.10 as historical knowledge and activates Python 3.12.
4. An unverified source claims that the server uses Python 3.9.
5. The system disputes the conflicting information instead of overwriting trusted knowledge.

Users can retrieve both the current Python version and the version used at an earlier date.

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Vercel - React Frontend]
    B --> C[Authentication Layer]
    C --> D[Render - FastAPI Backend]
    D --> E[Knowledge Extraction]
    E --> F[Gemini AI]
    E --> G[Conflict Detection]
    G --> H[Decision Engine]
    H --> I[(Neon PostgreSQL)]
    I --> J[Temporal Reasoning]
    I --> K[Knowledge Graph]
    I --> L[Hybrid Search]
    L --> M[AI Memory Assistant]
    M --> F
    M --> B
```


## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React.js, Vite, JavaScript |
| Backend | Python 3.13, FastAPI, Uvicorn |
| Cloud Database | Neon PostgreSQL |
| Local Database | SQLite |
| ORM | SQLAlchemy |
| AI Engine | Google Gemini |
| Graph Processing | NetworkX |
| Visualization | React Force Graph, Recharts |
| API Communication | Axios, REST API |
| Authentication | Bearer Token Access Protection |
| Containerization | Docker |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |
| Version Control | Git, GitHub |

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite, PostgreSQL configuration support |
| ORM | SQLAlchemy |
| AI | Google Gemini |
| Graph Processing | NetworkX |
| Visualization | React Force Graph, Recharts |
| API Communication | Axios, REST API |
| Deployment Preparation | Docker, Vercel configuration |
| Version Control | Git |

## Memory Lifecycle

| Status | Description |
|---|---|
| Pending | Newly ingested knowledge awaiting evaluation |
| Active | Currently accepted knowledge |
| Historical | Previously valid knowledge |
| Disputed | Conflicting knowledge requiring stronger evidence |
| Quarantined | Suspicious or low-confidence knowledge |
| Rejected | Invalid or unacceptable knowledge |

## Project Structure

```text
spectov/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── public/
│   ├── .env.example
│   ├── package.json
│   └── vercel.json
├── docs/
├── datasets/
├── .gitignore
└── README.md
```

## Local Installation

### Prerequisites

- Python 3.13
- Node.js and npm
- Git
- Google Gemini API key

### Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Configure the Gemini API key in `backend/.env`.

```env
DATABASE_URL=sqlite:///./memorymesh.db
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_FALLBACK_MODELS=gemini-3.5-flash,gemini-3.7-flash
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Start the backend:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

Open a separate terminal.

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev -- --port 5173 --strictPort
```

Frontend environment configuration:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```

## Application URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| Swagger Documentation | http://localhost:8000/docs |
| Health Check | http://localhost:8000/api/health |

## API Overview

The backend provides 23 API paths covering:

- Source management
- Memory management
- Knowledge ingestion
- Conflict resolution
- Temporal reasoning
- Knowledge graph
- Hybrid search
- AI assistant
- System monitoring

Complete machine-readable API documentation is available in `docs/openapi.json`.

## Testing and Validation

| Module | Passed | Total |
|---|---:|---:|
| Conflict Detector | 6 | 6 |
| Decision Engine | 8 | 8 |
| Conflict Resolution | 15 | 15 |
| Temporal Reasoning | 10 | 10 |
| Knowledge Graph | 9 | 9 |
| Search Engine | 15 | 15 |
| AI Memory Assistant | 17 | 17 |
| **Total** | **80** | **80** |

The frontend also passed ESLint validation and production build checks.

Run backend regression tests:

```powershell
cd backend
Get-ChildItem tests -Filter "test_*.py" | ForEach-Object {
    python -m ("tests." + $_.BaseName)
}

```
### Additional Validation

| Test Category | Result |
|---|---|
| Core Backend Tests | 80/80 Passed |
| Backend Security Tests | 9/9 Passed |
| Frontend Authentication Tests | 7/7 Passed |
| Cloud Database API Tests | 7/7 Passed |
| ESLint Validation | Passed |
| Production Build | Passed |
| PostgreSQL Connectivity | Passed |
| Automatic AI Model Fallback | Passed |

## Real-World Applications

- Enterprise knowledge management
- Long-term AI assistant memory
- IT infrastructure monitoring
- Research knowledge management
- Customer support knowledge systems
- Configuration history tracking
- Multi-source information validation

## Security

- Backend password-based access protection.
- Bearer token authorization for protected API endpoints.
- Unauthorized requests are rejected with HTTP 401.
- API credentials are stored in environment variables.
- Sensitive files and local databases are excluded from Git.
- Configurable CORS restrictions.
- HTTPS communication between frontend and backend.
- Unreliable memories are isolated from trusted knowledge.
- AI-generated citations are validated against retrieved memories.

The application currently uses shared-password authentication
for controlled demonstrations. Multi-user authentication,
role-based access control and rate limiting are planned
future improvements.

## Deployment Status

- [x] Backend implementation
- [x] Frontend implementation
- [x] Conflict detection and resolution
- [x] Temporal reasoning
- [x] Knowledge graph
- [x] Hybrid search
- [x] AI memory assistant
- [x] Authentication
- [x] Regression testing
- [x] GitHub repository
- [x] Neon PostgreSQL integration
- [x] Render backend deployment
- [x] Vercel frontend deployment

## Project Status

All 11 development phases have been completed.

MemoryMesh AI is deployed as a functional cloud-based
demonstration of a conflict-aware long-term AI memory engine.

The system supports knowledge extraction, contradiction
detection, intelligent conflict resolution, historical memory
preservation, semantic retrieval and evidence-backed AI responses.

Enterprise-level security, multi-user isolation and advanced
production monitoring remain future improvements.

## Future Improvements

- User authentication and role-based access control.
- Multi-tenant memory isolation.
- Dedicated vector database integration.
- Automated knowledge ingestion pipelines.
- Advanced source reliability evaluation.
- Production monitoring and rate limiting.

