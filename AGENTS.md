# Repository Guidelines

## Project Structure & Module Organization

This repository is for a full-stack KFC sales forecasting app. The README defines the intended stack: FastAPI, SQLAlchemy, PostgreSQL, React, TypeScript, Vite, and Docker Compose. At present, the repository only contains `README.md`, so keep future structure predictable:

- `backend/` for FastAPI application code, SQLAlchemy models, API routers, services, and database migrations.
- `frontend/` for the React/Vite TypeScript application.
- `tests/` or `backend/tests/` for backend tests; `frontend/src/**/*.test.tsx` for UI tests.
- `docker-compose.yml` at the repository root for local PostgreSQL and app services.

Keep generated files, virtual environments, dependency caches, and local database volumes out of git.

## Build, Test, and Development Commands

No runnable project commands are committed yet. When scaffolding is added, document the exact commands in `README.md` and keep this guide aligned. Expected examples:

- `docker compose up --build` starts the local stack.
- `cd backend && uvicorn app.main:app --reload` runs the API during backend development.
- `cd frontend && npm run dev` runs the Vite dev server.
- `cd backend && pytest` runs backend tests.
- `cd frontend && npm test` or `npm run test` runs frontend tests.

Do not add commands to automation or documentation until the corresponding config files exist.

## Coding Style & Naming Conventions

Use Python 3 style with 4-space indentation, typed function signatures where practical, and snake_case for modules, functions, and variables. FastAPI routers should be grouped by domain, for example `backend/app/api/forecasts.py`.

Use TypeScript with PascalCase React components, camelCase functions and variables, and kebab-case file names for non-component assets. Prefer small, focused modules over broad utility files.

## Testing Guidelines

Backend tests should use `pytest` and name files `test_*.py`. Cover forecast calculations, API validation, database access boundaries, and error cases. Frontend tests should verify user-visible workflows and component states, using `*.test.ts` or `*.test.tsx` naming.

## Commit & Pull Request Guidelines

This repository has no commit history yet, so use clear imperative commits such as `Add forecast API scaffold` or `Create Vite frontend shell`. Pull requests should include a short description, test results, linked issue or assignment requirement when relevant, and screenshots for UI changes.

## Security & Configuration Tips

Do not commit secrets, real credentials, or local `.env` files. Provide `.env.example` for required variables such as database URL, API host, and frontend environment settings.
