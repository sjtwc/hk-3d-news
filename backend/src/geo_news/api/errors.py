"""RFC 9457 problem responses and exception handlers."""

from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

PROBLEM_CONTENT_TYPE = "application/problem+json"


def problem(
    status_code: int,
    title: str,
    detail: str | None = None,
    *,
    type_uri: str = "about:blank",
    instance: str | None = None,
    errors: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    """Build an RFC 9457 problem+json response."""

    payload: dict[str, Any] = {"type": type_uri, "title": title, "status": status_code}
    if detail:
        payload["detail"] = detail
    if instance:
        payload["instance"] = instance
    if errors:
        payload["errors"] = errors
    return JSONResponse(status_code=status_code, content=payload, media_type=PROBLEM_CONTENT_TYPE)


def install_error_handlers(app: FastAPI) -> None:
    """Register problem+json handlers on the application."""

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        return problem(
            exc.status_code,
            title=str(exc.detail),
            instance=str(request.url.path),
            detail=None,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        return problem(
            422,
            title="Request validation failed",
            instance=str(request.url.path),
            errors=[dict(error) for error in exc.errors()],
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
        return problem(
            500,
            title="Internal server error",
            detail="The request could not be completed.",
            instance=str(request.url.path),
        )
