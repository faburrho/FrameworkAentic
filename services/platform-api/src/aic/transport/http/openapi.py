"""Build the OpenAPI contract from the platform API routes."""

from fastapi.openapi.utils import get_openapi

TRACE_HEADER = {"description": "Identificador de correlación del servidor.", "schema": {"type": "string", "format": "uuid"}}
ERROR_DETAILS = {
    "401": "Falta un token de desarrollo válido.",
    "404": "El recurso no existe dentro de la organización y el proyecto del solicitante.",
    "409": "El registro entra en conflicto con el estado actual.",
    "422": "La solicitud no cumple las restricciones del contrato.",
    "503": "PostgreSQL no está disponible.",
}
PROBLEM = {
    "type": "object",
    "required": ["type", "title", "status", "detail", "instance", "trace_id"],
    "properties": {
        "type": {"type": "string", "format": "uri-reference"},
        "title": {"type": "string"},
        "status": {"type": "integer", "minimum": 400, "maximum": 599},
        "detail": {"type": "string"},
        "instance": {"type": "string", "format": "uri-reference"},
        "trace_id": TRACE_HEADER["schema"],
        "errors": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["location", "code"],
                "properties": {
                    "location": {"type": "array", "items": {"type": ["string", "integer"]}},
                    "code": {"type": "string"},
                },
            },
        },
    },
}


def build_openapi(app):
    document = get_openapi(title=app.title, version=app.version, routes=app.routes)
    document["info"]["description"] = (
        "El servidor determina organization_id a partir del contexto autenticado. "
        "Las solicitudes y consultas quedan limitadas a esa organización. "
        "X-Trace-Id corresponde a trace_id en errores y correlation_id en los eventos."
    )
    schemas = document["components"]["schemas"]
    schemas["ProblemDetails"] = PROBLEM

    for path, methods in document["paths"].items():
        for method, operation in methods.items():
            responses = operation["responses"]
            error_codes = []
            if path.startswith("/api/v1/"):
                error_codes.extend(["401", "503"])
                if "{" in path:
                    error_codes.append("404")
                if (path == "/api/v1/projects" and method == "post") or path.endswith("/review"):
                    error_codes.append("409")
            elif path == "/health/ready":
                error_codes.append("503")
            if "422" in responses:
                error_codes.append("422")

            for code in error_codes:
                response = {
                    "description": ERROR_DETAILS[code],
                    "content": {
                        "application/problem+json": {
                            "schema": {"$ref": "#/components/schemas/ProblemDetails"},
                        },
                    },
                }
                if code == "401":
                    response["headers"] = {"WWW-Authenticate": {"schema": {"type": "string"}}}
                responses[code] = response

            for response in responses.values():
                response.setdefault("headers", {})["X-Trace-Id"] = TRACE_HEADER

    for unused in ("HTTPValidationError", "ValidationError"):
        schemas.pop(unused, None)
    return document
