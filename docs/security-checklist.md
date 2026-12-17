# Security Checklist

- [Implemented] Public registration accepts only CLIENT or SURVEYOR.
- [Implemented] Passwords are Argon2 hashes.
- [Implemented] Access tokens are short-lived signed JWTs.
- [Implemented] Refresh token values are digest-only in the database and can be revoked.
- [Implemented] Protected endpoints require authentication.
- [Implemented] Administrative operations require SUPER_ADMIN.
- [Implemented] Client and surveyor ownership checks protect request operations.
- [Implemented] Pydantic validates request schemas.
- [Implemented] SQLAlchemy parameterizes database operations.
- [Implemented] CORS origins come from environment configuration.
- [Implemented] Secrets are not hardcoded in source; `.env` is ignored.
- [Pending production] HTTPS/TLS depends on the hosting provider.
- [Pending production] Rate limiting depends on hosting architecture.
- [Pending implementation] Private document upload/storage must be added before accepting sensitive files.

Administrator verification is a platform workflow and not a claim of government licensing compliance.
