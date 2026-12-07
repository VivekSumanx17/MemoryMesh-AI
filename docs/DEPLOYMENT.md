# Deployment Guide

## Deployed Infrastructure

- GitHub: Source control
- Render: Backend hosting
- Vercel: Frontend hosting
- Neon: PostgreSQL database

## Backend Environment Variables

DATABASE_URL
GEMINI_API_KEY
GEMINI_MODEL
GEMINI_FALLBACK_MODELS
CORS_ORIGINS
APP_ACCESS_PASSWORD

## Frontend Environment Variables

VITE_API_BASE_URL

## Backend Configuration

Dockerfile is provided in the backend directory.
Use Python 3.13 to match the tested environment.

## Frontend Configuration

Root directory: frontend
Build command: npm run build
Output directory: dist

## Pre-deployment Requirements

- Configure authentication and access protection.
- Verify PostgreSQL integration.
- Verify production CORS configuration.
- Protect API credentials.
- Configure HTTPS.
- Perform live integration tests.

## Public Guest Demo Deployment

| Component | Configuration |
|---|---|
| Frontend | Vercel |
| Demo Backend | Render |
| Demo Database | Isolated SQLite |
| Authentication | Passwordless guest access |
| AI Integration | Google Gemini |
| Owner Workspace | Separate password-protected backend |

**Frontend:** https://memory-mesh-ai.vercel.app/

**Demo Backend:** https://memorymesh-ai-demo.onrender.com

### Security and Isolation

The public demonstration operates independently of the private owner workspace.

- Separate backend and database
- General request limit: 600 requests per hour per backend process
- Configured write limit: 60 requests per hour per backend process
- Private API endpoints require owner authentication on the owner backend
- Swagger and OpenAPI documentation restricted on the demo backend

### Environment Configuration

- `DEMO_MODE=true`
- `DATABASE_URL=sqlite:////tmp/memorymesh-demo.db`
- `VITE_DEMO_API_BASE_URL=https://memorymesh-ai-demo.onrender.com/api`

### Known Limitations

- Demo records are shared among guests.
- Temporary database contents may reset during backend restarts.
- In-memory rate-limit counters reset during backend restarts.
