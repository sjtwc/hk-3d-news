"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from geo_news.api.errors import install_error_handlers
from geo_news.api.middleware import SecurityHeadersMiddleware
from geo_news.api.routes import (
    articles,
    districts,
    health,
    ingestion,
    markers,
    meta,
    reports,
    sources,
)
from geo_news.core.config import get_settings
from geo_news.core.logging import configure_logging, get_logger
from geo_news.core.metrics import instrument_app
from geo_news.db.session import dispose_db, init_db

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    if settings.auto_create_schema:
        try:
            await init_db()
        except Exception as exc:  # pragma: no cover - depends on local database
            logger.warning("schema_bootstrap_skipped", error=str(exc))
    yield
    await dispose_db()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        openapi_url=f"{settings.api_prefix}/openapi.json",
    )
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )
    install_error_handlers(app)
    instrument_app(app)

    for router in (
        health.router,
        districts.router,
        markers.router,
        articles.router,
        meta.router,
        reports.router,
        sources.router,
        ingestion.router,
    ):
        app.include_router(router, prefix=settings.api_prefix)

    @app.get("/", include_in_schema=False)
    async def root() -> dict[str, str]:
        return {"name": settings.app_name, "docs": "/docs"}

    return app


app = create_app()
