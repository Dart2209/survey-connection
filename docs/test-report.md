# Test Report

## Environment

- Test run date: 2026-12-16
- Python: 3.15 development interpreter in workspace
- Database: isolated temporary SQLite database
- Test framework: pytest

## Actual result

Command: `python -m pytest -q`

Result: `7 passed, 12 warnings`

## Covered behavior

- Application health and public service listing.
- Argon2 password hashing and verification.
- Public registration prevents the SUPER_ADMIN role.
- Client and surveyor registration.
- Protected route rejects an unauthenticated request.
- Login issues an access token and protected profile access succeeds.
- Profile model setup remains available.

## Remaining manual checks

A live PostgreSQL deployment should verify migration, external CORS, HTTPS, refresh revocation and the complete approval/request/review demonstration.
