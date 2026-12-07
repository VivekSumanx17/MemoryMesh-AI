# Deployment Guide

## Proposed Infrastructure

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

Public deployment remains pending.
