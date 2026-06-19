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
- Idempotent seed data for stores, products, store-product availability, and historical demo sales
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

On startup, the backend creates database tables and seeds demo data when missing. The seed includes KFC Hadera, KFC Netanya, KFC Tel Aviv, six products, active store-product links, and 45 days of realistic historical sales across configured business hours. Historical sales are generated only when the `sales` table is empty, so restarting the app does not duplicate demo transactions.

To reset the database and reseed from scratch:

```bash
docker compose down -v
docker compose up --build
```

## Configuration

Backend configuration lives in:

```text
backend/config.yaml
```

The database connection is configured with the `DATABASE_URL` environment variable in `docker-compose.yml`.
