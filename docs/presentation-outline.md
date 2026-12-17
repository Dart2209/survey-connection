# Presentation and Demonstration Guide

## Problem and solution

Explain why clients need a trustworthy method to find surveyors and why surveyors need centralized professional discovery.

## Live sequence

1. Open Swagger and the health endpoint.
2. Register a client and surveyor with safe demonstration accounts.
3. Login and show a protected `/auth/me` response.
4. Show a pending surveyor profile.
5. Login as Super Admin and approve the surveyor.
6. Search by service and location.
7. Create a service request.
8. Accept and progress the request as the surveyor.
9. Complete the request and submit a review as the client.
10. Attempt an unauthorized administrator or owner action and show `401`/`403`.
11. Show pytest results and deployment status.

## Likely viva answers

- FastAPI uses Python type hints and Pydantic for validation.
- REST maps resources to URLs and uses HTTP methods semantically.
- SQLAlchemy models use foreign keys and constraints for integrity.
- Argon2 protects passwords; JWT carries short-lived identity claims.
- Authorization is enforced in FastAPI dependencies, not only in a frontend.
- PostgreSQL is selected for relational production deployment.
