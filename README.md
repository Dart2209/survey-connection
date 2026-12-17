# Survey Connection

Survey Connection is a FastAPI REST platform for connecting clients with professional land surveyors. It includes role-based authentication, surveyor verification, service/location discovery, service requests, reviews, notifications and administrator oversight.

## Run locally

```powershell
cd "c:\Users\PLS LTD\Desktop\fast API. SURVEY CONNECTION\survey_connection\backend"
& "..\..\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload
```

Open:

- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health
- API base: http://127.0.0.1:8000/api/v1

In Swagger, use `POST /api/v1/auth/login` to submit your email and password and get an access token. Then click **Authorize** and paste the token to authorize protected API calls.

Local default database: SQLite (`survey_connection.db`). Copy `.env.example` to `.env` and configure PostgreSQL for production.

## Run tests

```powershell
& "..\..\.venv\Scripts\python.exe" -m pytest -q
```

## PostgreSQL and Docker

```powershell
Copy-Item backend/.env.example backend/.env
docker compose up --build
```

Set a strong `JWT_SECRET` and Super Admin credentials before starting production. Never commit `.env`.

## Seed a Super Admin securely

```powershell
$env:SUPER_ADMIN_EMAIL="admin@example.com"
$env:SUPER_ADMIN_PASSWORD="replace-with-a-long-random-password"
& "..\..\.venv\Scripts\python.exe" seed.py
```

## Documentation

- Requirements: `docs/requirements.md`
- Architecture: `docs/architecture.md`
- ERD source: `docs/erd.mmd`
- API guide: `docs/api-guide.md`
- Test report: `docs/test-report.md`
- Presentation guide: `docs/presentation-outline.md`
- Deployment: `docs/deployment.md`
- Security checklist: `docs/security-checklist.md`
- Assessment traceability: `docs/traceability-matrix.md`
