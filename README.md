# KFC Sales Forecast App

Fullstack home assignment for generating daily product sales forecasts per store.

Tech stack:
- Backend: FastAPI, SQLAlchemy, PostgreSQL
- Frontend: React, TypeScript, Vite
- DB: PostgreSQL
- Docker: docker-compose

## Current Scope

This repository currently includes the runnable full-stack assignment implementation. It is in phase 1 of a service split:

- `services/api-gateway` keeps the external API stable on port `8000`
- `services/catalog-service` owns stores, products, and store-product reference data
- `services/sales-service` owns extracted sales and sale items for future forecast-service use
- `services/forecast-service` owns forecast runs, forecast items, forecast generation, and the scheduler
- `services/legacy-backend` remains temporarily during the incremental split, but forecast routes no longer point to it
- SQLAlchemy models
- PostgreSQL database
- Idempotent seed data for stores, products, store-product availability, and historical demo sales
- Manual and scheduled forecast generation via `forecast-service`
- React + TypeScript frontend with TanStack Query
- Docker Compose services for `db`, `api-gateway`, `catalog-service`, `sales-service`, `forecast-service`, `legacy-backend`, and `frontend`

The legacy backend is temporary and can be removed after the service split is fully verified.

## Run Locally With Docker

Build and start PostgreSQL, the services, and the frontend:

```bash
docker compose up --build
```

Frontend:

```text
http://localhost:3000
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

On startup, the backend creates database tables and always seeds reference data for KFC Hadera, KFC Netanya, KFC Tel Aviv, six products, and active store-product links.

Demo historical sales are enabled by default for assignment review. When enabled, the app generates 45 days of realistic historical sales across configured business hours, but only when the `sales` table is empty, so restarting the app does not duplicate demo transactions. In production, sales ingestion would come from a POS/order system rather than the demo generator.

Disable demo historical sales in `backend/config.yaml`:

```yaml
demo:
  enabled: false
  historical_sales_days: 45
```

## Frontend

The frontend is a Vite React app served at `http://localhost:3000`. It fetches stores, lets the user select a forecast date, displays forecast rows, and can trigger manual forecast generation for the selected date.

The API base URL is read from `VITE_API_BASE_URL` and defaults to:

```text
http://localhost:8000
```

The backend enables CORS for `http://localhost:3000` and `http://127.0.0.1:3000`.

## Services

The frontend calls only the API Gateway:

```text
VITE_API_BASE_URL=http://localhost:8000
```

Current internal routing:

- `GET /api/stores` -> `catalog-service /stores`
- `POST /api/forecasts/generate` -> `forecast-service /forecasts/generate`
- `GET /api/forecasts` -> `catalog-service /stores/{store_id}`, then `forecast-service /forecasts?store_external_code=...`
- `GET /api/forecasts/dates` -> `forecast-service /forecasts/dates`

Phase-3 adds `forecast-service` as an internal service. It calls catalog-service for active store-products and sales-service for hourly historical totals. It does not read catalog or sales databases directly.

Sales-service exposes hourly totals for future forecast-service use:

```text
GET /sales/hourly-totals?from_date=YYYY-MM-DD&to_date=YYYY-MM-DD&timezone=Asia/Jerusalem
```

Rows are aggregated by `store_external_code`, `product_sku`, `local_date`, and `hour`. Across service boundaries, sales uses stable business identifiers instead of catalog database IDs.

Internal service ports:

- `api-gateway`: `8000`
- `legacy-backend`: `8010`
- `catalog-service`: `8011`
- `sales-service`: `8012`
- `forecast-service`: `8013`

## Forecast Algorithm

Forecast generation uses `backend/config.yaml` for timezone, history window, and business hours. For each active store-product pair and business hour, the backend first aggregates historical sales into daily hourly totals by store, product, local business date, and local hour. It then averages those daily hourly totals across the configured history window and rounds the result to a whole-number `predicted_quantity`.

This intentionally does not average individual `sale_items.quantity` rows directly. Regenerating the same target date is idempotent: the backend keeps one `forecast_runs` row per target date, deletes existing `forecast_items` for that date, and inserts the recalculated items.

## Scheduler

APScheduler starts during FastAPI startup after database initialization and seed data. When `scheduler.enabled` is `true`, it registers one daily job that generates tomorrow's forecast in the configured timezone. Manual generation through `POST /api/forecasts/generate` remains available for testing.

To change the daily generation time, edit `backend/config.yaml`:

```yaml
forecast:
  generation_time: "02:00"
  timezone: "Asia/Jerusalem"
scheduler:
  enabled: true
```

For production, do not run this scheduler in every API replica. Move the job to a dedicated worker, cron process, or scheduler service to avoid duplicate scheduled executions.

## Testing

Backend tests use pytest and run against the PostgreSQL service from Docker Compose:

```bash
docker compose up --build -d
docker compose exec legacy-backend pytest
```

Frontend type-check and production build:

```bash
cd frontend
npm run build
```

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
