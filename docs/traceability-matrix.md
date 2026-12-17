# Assessment Traceability Matrix

| Mark criterion | Evidence | Implementation |
|---|---|---|
| Task 1 / 4 | Problem, users and requirements | `docs/requirements.md` |
| Task 2 / 7 | ERD and relational schema | `docs/erd.mmd`, `app/models.py` |
| Task 3 / 12 | REST resources and validation | `app/routers/*.py`, `app/schemas.py` |
| Task 4 / 7 | JWT, Argon2 and RBAC | `app/core/security.py`, `app/dependencies.py` |
| Task 5 / 5 | OpenAPI and API guide | FastAPI `/docs`, `docs/api-guide.md`, `postman/*.json` |
| Task 7 / 5 | Docker and deployment guide | `Dockerfile`, `docker-compose.yml`, `docs/deployment.md` |
| Task 8 / 10 | Presentation guide | `docs/presentation-outline.md`, Swagger and test evidence |
| Testing support | Automated tests | `tests/test_api.py`, `docs/test-report.md` |

Deployment remains marked honestly as pending until a live provider URL is verified.
