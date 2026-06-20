# KFC Sales Forecast App

Fullstack home assignment for generating daily product sales forecasts per store, product, and business hour.

Tech stack:
- Backend: FastAPI, SQLAlchemy, PostgreSQL
- Frontend: React, TypeScript, Vite
- DB: PostgreSQL
- Docker: docker-compose

## Overview

This repository includes the runnable full-stack assignment implementation as a service-oriented monorepo:

- `services/api-gateway` keeps the external API stable on port `8000`
- `services/catalog-service` owns stores, products, and store-product reference data
- `services/sales-service` owns sales, sale items, demo historical sales, and hourly sales totals
- `services/forecast-service` owns forecast runs, forecast items, forecast generation, and the scheduler
- PostgreSQL with one logical database per backend service
- Idempotent seed data for stores, products, store-product availability, and historical demo sales
- Manual and scheduled forecast generation via `forecast-service`
- React + TypeScript frontend with TanStack Query
- Docker Compose services for `db`, `api-gateway`, `catalog-service`, `sales-service`, `forecast-service`, and `frontend`

Only the API Gateway and frontend are exposed to the host. Internal services communicate over the Docker network.

## Architecture

```text
Frontend (localhost:3000)
  |
  v
API Gateway (localhost:8000)
  |
  +--> Catalog Service  --> catalog_db
  +--> Sales Service    --> sales_db
  +--> Forecast Service --> forecast_db
         |
         +--> calls Catalog Service for active store-products
         +--> calls Sales Service for historical hourly totals
```

Service ownership:

- `catalog-service` owns `stores`, `products`, and `store_products`.
- `sales-service` owns `sales` and `sale_items`.
- `forecast-service` owns `forecast_runs` and `forecast_items`.
- `api-gateway` keeps the frontend API stable and translates frontend `store_id` requests to service-level business identifiers.

## Run Locally With Docker

Build and start PostgreSQL, the services, and the frontend:

```bash
docker compose up --build
```

Frontend:

```text
http://localhost:3000
```

API Gateway / Backend API:

```text
http://localhost:8000
```

API docs:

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

## Frontend

The frontend is a Vite React app served at `http://localhost:3000`. It fetches stores, lets the user select a forecast date, displays forecast rows, and can trigger manual forecast generation for the selected date.

The API base URL is read from `VITE_API_BASE_URL` and defaults to:

```text
http://localhost:8000
```

The API Gateway enables CORS for `http://localhost:3000` and `http://127.0.0.1:3000`.

## Services

The frontend calls only the API Gateway:

```text
VITE_API_BASE_URL=http://localhost:8000
```

Internal routing:

- `GET /api/stores` -> `catalog-service /stores`
- `POST /api/forecasts/generate` -> `forecast-service /forecasts/generate`
- `GET /api/forecasts` -> `catalog-service /stores/{store_id}`, then `forecast-service /forecasts?store_external_code=...`
- `GET /api/forecasts/dates` -> `forecast-service /forecasts/dates`

Forecast-service calls catalog-service for active store-products and sales-service for hourly historical totals. It does not read catalog or sales databases directly.

Sales-service exposes hourly totals for forecast-service:

```text
GET /sales/hourly-totals?from_date=YYYY-MM-DD&to_date=YYYY-MM-DD&timezone=Asia/Jerusalem
```

Rows are aggregated by `store_external_code`, `product_sku`, `local_date`, and `hour`. Across service boundaries, sales uses stable business identifiers instead of catalog database IDs.

Internal service ports are Docker-network only:

- `api-gateway`: `8000`
- `catalog-service`: `8011`
- `sales-service`: `8012`
- `forecast-service`: `8013`

PostgreSQL is also internal-only. From the host, use only `http://localhost:3000` for the UI and `http://localhost:8000` for the API Gateway.

## Demo Data

On startup, services create their own database tables. Catalog-service always seeds reference data for KFC Hadera, KFC Netanya, KFC Tel Aviv, six products, and active store-product links.

Sales-service demo historical sales are enabled by default so the assignment is self-contained. When enabled, it generates 45 days of realistic historical sales across configured business hours, but only when the `sales` table is empty, so restarts do not duplicate demo transactions. In production, sales ingestion would come from POS/order systems rather than the demo generator.

Disable demo historical sales in `services/sales-service/config.yaml`:

```yaml
demo:
  enabled: false
  historical_sales_days: 45
```

## Forecast Algorithm

Forecast generation uses `services/forecast-service/config.yaml` for timezone, history window, and business hours. Sales-service first aggregates historical sales into daily hourly totals by store, product, local business date, and local hour. Forecast-service then averages those daily hourly totals across the configured history window and rounds the result to a whole-number `predicted_quantity`.

This intentionally does not average individual `sale_items.quantity` rows directly.

Forecast regeneration is idempotent. Regenerating the same target date keeps one `forecast_runs` row, deletes previous `forecast_items` for that date, and inserts recalculated items. The database also enforces uniqueness per store, product, forecast date, and hour.

## Scheduler

APScheduler runs inside `forecast-service`. During startup, when `scheduler.enabled` is `true`, it registers one daily job at the configured generation time. The job generates tomorrow's forecast in the configured timezone. Manual generation through `POST /api/forecasts/generate` remains available for testing.

To change the daily generation time, edit `services/forecast-service/config.yaml`:

```yaml
forecast:
  generation_time: "02:00"
  timezone: "Asia/Jerusalem"
scheduler:
  enabled: true
```

For production, do not run this scheduler in every API replica. Move the job to a dedicated worker, cron process, or scheduler service to avoid duplicate scheduled executions.

## Testing

Service tests use pytest and run against the PostgreSQL service from Docker Compose:

```bash
docker compose up --build -d
docker compose exec forecast-service pytest
docker compose exec sales-service pytest
```

Frontend type-check and production build:

```bash
cd frontend
npm run build
```

Submission verification:

```bash
docker compose config
docker compose down -v --remove-orphans
docker compose up --build -d
docker compose ps
curl http://localhost:8000/health
curl http://localhost:8000/api/stores
curl -X POST http://localhost:8000/api/forecasts/generate
curl http://localhost:8000/api/forecasts/dates
curl "http://localhost:8000/api/forecasts?store_id=1&date=YYYY-MM-DD"
docker compose exec forecast-service pytest
docker compose exec sales-service pytest
cd frontend && npm run build
```

To reset the database and reseed from scratch:

```bash
docker compose down -v
docker compose up --build
```

## Configuration

Service configuration lives in:

```text
services/sales-service/config.yaml
services/forecast-service/config.yaml
```

Key settings:

- `services/forecast-service/config.yaml`: generation time, timezone, business hours, history window, and scheduler enabled flag.
- `services/sales-service/config.yaml`: timezone, business hours, catalog-service URL, and demo data settings.
- `docker-compose.yml`: service URLs and `DATABASE_URL` values.

Database connections are configured with `DATABASE_URL` environment variables in `docker-compose.yml`.
