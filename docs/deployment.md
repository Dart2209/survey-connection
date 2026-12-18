# Hosting and Deployment Guide

This guide deploys the Survey Connection **FastAPI backend** and its PostgreSQL database to Render. The project already has a Render Blueprint in [`render.yaml`](../render.yaml), so Render can create and manage both resources from one setup.

The backend is an API, not a user-facing website. Once deployed, anyone can open its public Render URL, use the interactive API documentation at `/docs`, and call the API under `/api/v1`. Endpoints that require authentication remain protected.

## What the Render Blueprint creates

- **Web service:** builds the Docker image using [`backend/Dockerfile`](../backend/Dockerfile) and runs the FastAPI application.
- **PostgreSQL database:** stores hosted application data.
- **Environment configuration:** connects the API to the database, generates a JWT signing secret, and sets production mode.
- **Health check:** Render checks `/health` to see whether the API and database are available.

The database and API are created in the same Render account. Keep them in the same region so the API can use the database's internal connection.

## Before you start

1. Create or sign in to a [Render account](https://dashboard.render.com/).
2. Make sure the GitHub repository is connected to that account. The project repository is [Dart2209/survey-connection](https://github.com/Dart2209/survey-connection).
3. Confirm that the branch you will deploy contains `render.yaml` at the repository root and `backend/Dockerfile`.
4. Do not commit a real `.env` file, database password, JWT secret, or administrator password. [`backend/.env.example`](../backend/.env.example) contains example values only; do not use its placeholder secrets for a public deployment.

## Deploy the free demo

The current Blueprint sets both the web service and PostgreSQL database to Render's `free` plan.

1. Open the [Render Dashboard](https://dashboard.render.com/).
2. Select **New +** and then **Blueprint**.
3. Connect GitHub if prompted. Grant Render access to the project repository.
4. Select `Dart2209/survey-connection` and the `main` branch.
5. Confirm that Render finds the root-level `render.yaml`. Review the resources it plans to create:
   - `survey-connection-api`
   - `survey-connection-db`
6. Apply the Blueprint.
7. When prompted for `SUPER_ADMIN_EMAIL`, enter the email address for your administrator account. For `SUPER_ADMIN_PASSWORD`, enter a strong, unique password and save it securely. These values are private environment variables; do not put them in the repository.
8. Wait for the PostgreSQL database to become available and for the web service's first deploy to finish. Open the service's **Logs** if a build or startup fails.
9. In Render, open the web service and copy its public `onrender.com` URL. The URL will be similar to `https://survey-connection-api.onrender.com`; use the actual URL shown in your dashboard.

The Blueprint supplies `DATABASE_URL` from the Render database's connection string. The backend converts Render's `postgresql://` URL to the `psycopg` driver used by this project. Tables are created at application startup. The starter services and locations are seeded, and the administrator account is created if both administrator environment variables are set.

## Verify the live deployment

Replace `<your-render-url>` below with the public URL shown on the Render web service page.

1. Open `https://<your-render-url>/`. The response should identify the API.
2. Open `https://<your-render-url>/health`. A successful response should look like:

   ```json
   {
     "status": "healthy",
     "database": "connected"
   }
   ```

3. Open `https://<your-render-url>/docs` to use Swagger UI.
4. In Swagger, try `GET /api/v1/services`. The initial services should be listed.
5. To test administrator access:
   - Use `POST /api/v1/auth/login` with the administrator email and password entered during setup.
   - Copy the returned access token.
   - Select **Authorize** in Swagger and enter the token as a Bearer token.
   - Try an administrator-protected endpoint.
6. Test public registration or login only with test accounts. Do not use real customer data while evaluating the demo.

The API base path is `https://<your-render-url>/api/v1`. The root URL and `/docs` are public; individual API operations may require a valid access token and role.

## Free-plan limitations and persistent hosting

The free configuration is appropriate for a short demonstration, not for important or long-term records:

- A free Render web service spins down after 15 minutes without traffic. The first request after it sleeps may take about a minute while the service starts.
- A free Render PostgreSQL database expires 30 days after creation. Data in that database must be exported or migrated before expiry.
- Render web service filesystems are ephemeral. The deployed service uses PostgreSQL, not the local SQLite database, for persistent application data.
- The SQLite database on your computer is **not copied** to Render. The hosted database starts separately.

If you need the API to stay responsive and keep its data long term, choose paid plans for both the web service and PostgreSQL database. Before creating the Blueprint, change the two `plan: free` entries in [`render.yaml`](../render.yaml) to paid plan identifiers currently supported by Render. Check Render's [compute plans](https://render.com/docs/compute-plans) and [PostgreSQL plans](https://render.com/docs/postgresql-creating-connecting) for current options and prices. A paid web service alone does not prevent a free database from expiring; a paid database alone does not prevent a free web service from sleeping.

Set a spending limit or review billing in Render before creating paid resources. Pricing and plan availability can change.

## Updating the deployment

When you change the API:

1. Commit and push the changes to the GitHub branch connected to Render (currently `main`).
2. If automatic deploys are enabled, Render will build and deploy the new commit. Otherwise, open the web service and select **Manual Deploy → Deploy latest commit**.
3. Watch the deploy logs, then check `/health` and `/docs` again.

Changes to `render.yaml` should be pushed as well. In Render, review and apply the Blueprint update so changes to the web service or database configuration take effect.

## Environment variables and secrets

The Blueprint configures these variables:

| Variable | Set by | Purpose |
|---|---|---|
| `DATABASE_URL` | Render database reference | Connects the API to Render PostgreSQL |
| `JWT_SECRET` | Generated by Render | Signs access and refresh tokens |
| `ENVIRONMENT` | Blueprint (`production`) | Enables production error handling |
| `SUPER_ADMIN_EMAIL` | Entered during Blueprint setup | Creates the initial Super Admin |
| `SUPER_ADMIN_PASSWORD` | Entered during Blueprint setup | Sets the initial Super Admin password |

Other supported settings, including `JWT_ALGORITHM`, token lifetimes, and `ALLOWED_ORIGINS`, have defaults in the backend configuration. If you later host a separate frontend, add its exact HTTPS origin to `ALLOWED_ORIGINS` in the Render service's environment settings. Do not use a wildcard origin for a production frontend.

Never paste database URLs or secret values into source code, screenshots, issue trackers, or public messages. If a secret is exposed, replace it in Render and redeploy.

## Using a custom domain

The Render-provided `onrender.com` address is already public and is sufficient for a submission demo. To use your own domain later, add it under the web service's **Settings → Custom Domains** and follow Render's DNS instructions. Wait for the TLS certificate to become active before sharing the HTTPS URL.

## Troubleshooting

### The deploy fails while building the image

- Confirm the repository has `backend/Dockerfile` and `backend/requirements.txt`.
- Confirm `rootDir: backend` remains set in `render.yaml`.
- Review the failed build section in the Render deploy logs.

### `/health` reports that the database is unavailable

- Wait for the Render PostgreSQL database to show as available.
- Confirm the web service's `DATABASE_URL` references `survey-connection-db` using its `connectionString`.
- Confirm the database and web service are in the same Render region.
- Check the service logs for the database connection error. Do not post the connection string publicly.

### Administrator login does not work

- Confirm both `SUPER_ADMIN_EMAIL` and `SUPER_ADMIN_PASSWORD` are set in the web service's environment.
- Confirm you are using those exact credentials with `POST /api/v1/auth/login`.
- After changing either value, trigger a new deploy or restart so startup can create the administrator if it does not already exist.

### The first request is slow

This is expected after a free web service has spun down. Make another request after the service has started, or use a paid web service to avoid free-plan spin-down.

## Local Docker test (optional)

From the project root, run:

```powershell
docker compose up --build
```

This uses the local Docker Compose configuration and is separate from the Render Blueprint. It does not publish the API to the internet.

## Official Render references

- [Blueprints](https://render.com/docs/blueprint-spec)
- [Render PostgreSQL](https://render.com/docs/postgresql-creating-connecting)
- [Free instance limitations](https://render.com/docs/free)
- [Custom domains](https://render.com/docs/custom-domains)
