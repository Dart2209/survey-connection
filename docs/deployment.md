# Deployment Guide

## Deploy to Render (free demo)

The repository includes a Render Blueprint at [`render.yaml`](../render.yaml). It creates the Docker-based API service and a PostgreSQL database.

1. Push the project to GitHub.
2. Sign in to [Render](https://dashboard.render.com/), choose **New → Blueprint**, and connect the GitHub repository.
3. Keep `render.yaml` as the Blueprint file and apply the configuration.
4. When prompted, enter `SUPER_ADMIN_EMAIL` and a strong `SUPER_ADMIN_PASSWORD`. Keep the password private.
5. Wait for the database and API service to finish deploying. Open the API service URL and check `/health` and `/docs`.

The Blueprint uses Render's PostgreSQL connection string. The backend normalizes Render's `postgresql://` URL to the installed `psycopg` driver.

### Free-tier limitations

- The free web service spins down after 15 minutes without traffic and can take about a minute to wake up.
- The free PostgreSQL database expires 30 days after creation. Export or migrate data before it expires.
- Local SQLite files are not used in this deployment; Render PostgreSQL is the service database.
- The local development database is not copied to the new hosted database.

These free plans are suitable for a temporary demo, not production use.

## Environment variables

Render sets `DATABASE_URL`, generates `JWT_SECRET`, and sets `ENVIRONMENT=production` from the Blueprint. The admin email and password are entered securely in Render during setup. If you later host a frontend, set `ALLOWED_ORIGINS` to its exact HTTPS origin.

The application creates missing tables at startup for this project. For a production deployment, add and run Alembic migrations before rollout.

## Local Docker

```bash
docker compose up --build
```
