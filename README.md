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

Generate a forecast manually:

```bash
curl -X POST http://localhost:8000/api/forecasts/generate
```

Generate for a specific target date:

```bash
curl -X POST http://localhost:8000/api/forecasts/generate \
  -H "Content-Type: application/json" \
  -d '{"target_date":"2026-06-20"}'
```

Fetch a store forecast:

```bash
curl "http://localhost:8000/api/forecasts?store_id=1&date=2026-06-20"
```

List available forecast dates:

```bash
curl http://localhost:8000/api/forecasts/dates
```

On startup, the backend creates database tables and seeds demo data when missing. The seed includes KFC Hadera, KFC Netanya, KFC Tel Aviv, six products, active store-product links, and 45 days of realistic historical sales across configured business hours. Historical sales are generated only when the `sales` table is empty, so restarting the app does not duplicate demo transactions.

## Forecast Algorithm

Forecast generation uses `backend/config.yaml` for timezone, history window, and business hours. For each active store-product pair and business hour, the backend first aggregates historical sales into daily hourly totals by store, product, local business date, and local hour. It then averages those daily hourly totals across the configured history window and rounds the result to a whole-number `predicted_quantity`.

This intentionally does not average individual `sale_items.quantity` rows directly. Regenerating the same target date is idempotent: the backend keeps one `forecast_runs` row per target date, deletes existing `forecast_items` for that date, and inserts the recalculated items.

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
