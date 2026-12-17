# API Guide

Base URL: `http://localhost:8000/api/v1`
Interactive documentation: `http://localhost:8000/docs`

## Authentication

Send a login access token as:

`Authorization: Bearer <access_token>`

### Register a client

```bash
curl -X POST http://localhost:8000/api/v1/auth/register -H "Content-Type: application/json" -d '{"email":"client@example.com","full_name":"Demo Client","password":"A-secure-password-123","role":"CLIENT"}'
```

Response: `201` with public user fields.

### Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login -H "Content-Type: application/json" -d '{"email":"client@example.com","password":"A-secure-password-123"}'
```

Response: `200` with `access_token` and `refresh_token`.

## Major endpoints

- `GET /api/v1/services` - public active services
- `GET /api/v1/locations` - public locations
- `GET /api/v1/surveyors/search?service_id=&location_id=&page=&size=` - public eligible surveyors
- `PATCH /api/v1/surveyors/me` - surveyor profile
- `POST /api/v1/requests` - client creates request
- `PATCH /api/v1/requests/{id}/status` - status transition
- `POST /api/v1/requests/{id}/review` - eligible client review
- `GET /api/v1/notifications` - authenticated notifications
- `POST /api/v1/admin/surveyors/{id}/approve` - administrator only

## Status codes

`200` read/update, `201` create, `204` delete, `400` bad request, `401` unauthenticated, `403` forbidden, `404` missing, `409` conflict, `422` validation error, `503` unhealthy database.
