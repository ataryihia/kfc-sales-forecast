import os
from typing import Any

import httpx
from fastapi import FastAPI, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

CATALOG_SERVICE_URL = os.getenv("CATALOG_SERVICE_URL", "http://catalog-service:8011")
LEGACY_BACKEND_URL = os.getenv("LEGACY_BACKEND_URL", "http://legacy-backend:8010")

app = FastAPI(title="KFC Forecast API Gateway", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["health"])
async def health() -> JSONResponse:
    async with httpx.AsyncClient(timeout=5.0) as client:
        services = {
            "catalog-service": await _check_upstream_health(client, CATALOG_SERVICE_URL),
            "legacy-backend": await _check_upstream_health(client, LEGACY_BACKEND_URL),
        }

    is_healthy = all(service_status == "ok" for service_status in services.values())
    return JSONResponse(
        status_code=status.HTTP_200_OK if is_healthy else status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "status": "ok" if is_healthy else "degraded",
            "services": services,
        },
    )


@app.get("/api/stores", tags=["catalog"])
async def get_stores() -> Response:
    return await _proxy("GET", f"{CATALOG_SERVICE_URL}/stores")


@app.post("/api/forecasts/generate", tags=["forecasts"])
async def generate_forecast(request: Request) -> Response:
    body = await request.body()
    return await _proxy(
        "POST",
        f"{LEGACY_BACKEND_URL}/api/forecasts/generate",
        content=body or None,
        headers=_forward_headers(request),
    )


@app.get("/api/forecasts", tags=["forecasts"])
async def get_forecast(request: Request) -> Response:
    return await _proxy("GET", f"{LEGACY_BACKEND_URL}/api/forecasts", params=dict(request.query_params))


@app.get("/api/forecasts/dates", tags=["forecasts"])
async def get_forecast_dates() -> Response:
    return await _proxy("GET", f"{LEGACY_BACKEND_URL}/api/forecasts/dates")


async def _proxy(
    method: str,
    url: str,
    *,
    params: dict[str, Any] | None = None,
    content: bytes | None = None,
    headers: dict[str, str] | None = None,
) -> Response:
    async with httpx.AsyncClient(timeout=30.0) as client:
        upstream_response = await client.request(method, url, params=params, content=content, headers=headers)
    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        media_type=upstream_response.headers.get("content-type"),
    )


def _forward_headers(request: Request) -> dict[str, str]:
    content_type = request.headers.get("content-type")
    return {"content-type": content_type} if content_type else {}


async def _check_upstream_health(client: httpx.AsyncClient, base_url: str) -> str:
    try:
        response = await client.get(f"{base_url}/health")
        return "ok" if response.status_code == status.HTTP_200_OK else "unhealthy"
    except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError):
        return "unavailable"
