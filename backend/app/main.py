from app.api import search
from app.api import temporal
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import init_db
from app.api import sources, memories, database
from app.api.ingest import router as ingest_router
from app.api import resolution
from app.api import graph
from app.api import assistant
import os
from dotenv import load_dotenv
from app.core.security import AccessProtectionMiddleware

load_dotenv()

app = FastAPI(
    title="MemoryMesh AI",
    description=(
        "Conflict-Aware Long-Term AI Memory Engine "
        "with Temporal Reasoning and Knowledge Graphs"
    ),
    version="1.0.0"
)
init_db()

app.include_router(sources.router)
app.include_router(memories.router)
app.include_router(database.router)
app.include_router(ingest_router)
app.include_router(resolution.router)
app.include_router(temporal.router)
app.include_router(graph.router)
app.include_router(search.router)
app.include_router(assistant.router)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(AccessProtectionMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def root():
    return {
        "project": "MemoryMesh AI",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "MemoryMesh AI Backend"
    }


@app.get("/api/system", tags=["System"])
def system_info():
    return {
        "name": "MemoryMesh AI",
        "version": "1.0.0",
        "description": "Intelligent Long-Term Memory Engine",
        "features": [
            "Knowledge Extraction",
            "Semantic Search",
            "Contradiction Detection",
            "Conflict Resolution",
            "Temporal Reasoning",
            "Confidence Scoring",
            "Knowledge Graph",
            "AI Memory Assistant"
        ]
    }

