# KFC Sales Forecast App

Fullstack home assignment for generating daily product sales forecasts per store.

Tech stack:
- Backend: FastAPI, SQLAlchemy, PostgreSQL
- Frontend: React, TypeScript, Vite
- DB: PostgreSQL
- Docker: docker-compose

## Current Scope

This repository currently includes the backend skeleton and Docker foundation:

- FastAPI backend
- SQLAlchemy models
- PostgreSQL database
- Idempotent seed data for stores, products, and store-product availability
- Docker Compose services for `db` and `backend`

The frontend, scheduler, and forecast generation are intentionally not implemented yet.

## Run Locally With Docker

Build and start the backend and PostgreSQL:

```bash
docker compose up --build
```

Backend API docs:

```text
http://localhost:8000/docs
```

Health check:

```text
http://localhost:8000/health
```

Stores endpoint:

```text
http://localhost:8000/api/stores
```

## Configuration

Backend configuration lives in:

```text
backend/config.yaml
```

The database connection is configured with the `DATABASE_URL` environment variable in `docker-compose.yml`.
