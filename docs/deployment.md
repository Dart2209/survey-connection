# Deployment Guide

Deployment status: no live provider credentials or public URL were available, so a live deployment URL is not fabricated. The project is deployment-ready.

## Recommended provider

Use a provider that supports a Python ASGI service and managed PostgreSQL, for example Render, Railway or Azure App Service.

## Database

Create a PostgreSQL database and set:

`DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE`

The application creates tables at startup for local demonstration. For PostgreSQL production, add Alembic migrations and run them before rollout.

## Required production environment variables

- `DATABASE_URL`
- `JWT_SECRET`
- `JWT_ALGORITHM`
- `ACCESS_TOKEN_MINUTES`
- `REFRESH_TOKEN_DAYS`
- `ALLOWED_ORIGINS`
- `SUPER_ADMIN_EMAIL`
- `SUPER_ADMIN_PASSWORD`
- `ENVIRONMENT=production`

## Commands

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Docker Compose:

```bash
docker compose up --build
```

## Deployment verification

After deployment, verify `/health`, `/docs`, registration, login and at least one protected endpoint from an external client.
