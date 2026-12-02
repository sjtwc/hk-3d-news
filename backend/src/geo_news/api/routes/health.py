"""Health probes."""

from fastapi import APIRouter, Depends, Response, status
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.core.config import get_settings
from geo_news.db.session import get_session
from geo_news.domain.schemas import HealthStatus

router = APIRouter(tags=["Health"])


@router.get("/health/live", response_model=HealthStatus)
async def liveness() -> HealthStatus:
    return HealthStatus(status="ok", checks={"process": True})


@router.get("/health/ready", response_model=HealthStatus)
async def readiness(response: Response, session: AsyncSession = Depends(get_session)) -> HealthStatus:
    settings = get_settings()
    checks: dict[str, bool] = {}
    try:
        await session.execute(text("SELECT 1"))
        checks["database"] = True
    except Exception:
        checks["database"] = False
    try:
        redis = Redis.from_url(settings.redis_url, socket_connect_timeout=1)
        checks["redis"] = bool(await redis.ping())
        await redis.aclose()
    except Exception:
        checks["redis"] = False
    healthy = all(checks.values())
    if not healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthStatus(status="ok" if healthy else "unavailable", checks=checks)
