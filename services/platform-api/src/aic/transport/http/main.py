from http import HTTPStatus
from contextlib import asynccontextmanager
from uuid import uuid4

import psycopg
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from aic.adapters.postgres import connect, migrate
from aic.transport.http.openapi import build_openapi
from aic.transport.http.resources import development_identities, router


@asynccontextmanager
async def lifespan(app):
    development_identities()
    migrate()
    yield


class PlatformAPI(FastAPI):
    def openapi(self):
        if self.openapi_schema is None:
            self.openapi_schema = build_openapi(self)
        return self.openapi_schema


app = PlatformAPI(title="FrameworkAgentic Platform API", version="1.0.0", lifespan=lifespan)
app.include_router(router)


@app.middleware("http")
async def correlate(request: Request, call_next):
    request.state.trace_id = uuid4()
    response = await call_next(request)
    response.headers["X-Trace-Id"] = str(request.state.trace_id)
    return response


def problem(request, status, title, detail, headers=None, validation_errors=None):
    body = {
        "type": "about:blank", "title": title, "status": status,
        "detail": detail, "instance": request.url.path,
        "trace_id": str(request.state.trace_id),
    }
    if validation_errors is not None:
        body["errors"] = validation_errors
    return JSONResponse(body, status_code=status, headers=headers, media_type="application/problem+json")


@app.exception_handler(HTTPException)
async def handle_http_error(request, exc):
    return problem(request, exc.status_code, HTTPStatus(exc.status_code).phrase, exc.detail, exc.headers)


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request, exc):
    errors = [{"location": error["loc"], "code": error["type"]} for error in exc.errors()]
    return problem(request, 422, "Unprocessable Content", "Solicitud inválida", validation_errors=errors)


@app.exception_handler(psycopg.OperationalError)
async def handle_database_error(request, exc):
    return problem(request, 503, "Service Unavailable", "PostgreSQL no está disponible")


@app.get("/health/live")
def liveness() -> dict[str, str]:
    return {"status": "alive"}


@app.get("/health/ready")
def readiness() -> dict[str, str]:
    with connect() as connection:
        connection.execute("SELECT 1")
    return {"status": "ready"}
