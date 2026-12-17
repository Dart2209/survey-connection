# Architecture

Survey Connection is a modular FastAPI REST application with SQLAlchemy 2.x and Pydantic v2.

## Layers

- `app/main.py`: application composition, middleware and startup.
- `app/core`: configuration, database and security.
- `app/models.py`: relational entity definitions.
- `app/schemas.py`: request and response contracts.
- `app/dependencies.py`: JWT authentication and role guards.
- `app/routers`: HTTP resources organized by domain.
- `tests`: isolated automated API tests.

## Security

Passwords use Argon2. Access tokens are short-lived JWT bearer tokens. Refresh tokens are random values stored only as SHA-256 digests and can be revoked. Role guards enforce authorization on the backend. SQLAlchemy parameterizes database operations. CORS is environment configurable.

## Database

SQLite is used for zero-setup local demonstration and tests. PostgreSQL 16 is configured through `DATABASE_URL` and Docker Compose for production-like deployment.
