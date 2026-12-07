# MemoryMesh AI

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
    A[React Dashboard] --> B[FastAPI REST API]
    B --> C[Knowledge Extraction]
    C --> D[Conflict Detection]
    D --> E[Decision Engine]
    E --> F[(Memory Database)]
    F --> G[Temporal Reasoning]
    F --> H[Knowledge Graph]
    F --> I[Hybrid Search]
    I --> J[AI Memory Assistant]
    C --> K[Google Gemini]
    J --> K
    J --> A
```

## Technology Stack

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

## Real-World Applications

- Enterprise knowledge management
- Long-term AI assistant memory
- IT infrastructure monitoring
- Research knowledge management
- Customer support knowledge systems
- Configuration history tracking
- Multi-source information validation

## Security

- API credentials are stored in environment variables.
- Sensitive environment files and local databases are excluded from Git.
- Configurable CORS origins are supported.
- Unreliable memories are isolated from trusted knowledge retrieval.
- AI assistant responses are validated against retrieved memory citations.

The current application is intended for local development and controlled demonstrations. Authentication and access controls must be configured before public deployment.

## Deployment Status

- Backend Docker configuration prepared.
- Frontend Vercel configuration prepared.
- PostgreSQL driver and connection configuration prepared.
- Local SQLite integration verified.
- Live PostgreSQL integration and public deployment remain pending.

## Future Improvements

- User authentication and role-based access control.
- Multi-tenant memory isolation.
- Dedicated vector database integration.
- Automated knowledge ingestion pipelines.
- Advanced source reliability evaluation.
- Production monitoring and rate limiting.

## Project Status

Core implementation and local regression testing completed successfully. Cloud deployment preparation is in progress.