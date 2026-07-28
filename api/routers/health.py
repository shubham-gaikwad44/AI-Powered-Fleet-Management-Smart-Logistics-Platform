import time
from typing import Dict, Any
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from api.deps import get_db, get_redis_client
from api.config import settings

router = APIRouter(tags=["Health & Status"])


class SystemHealthResponse(BaseModel):
    status: str = Field(..., json_schema_extra={"example": "healthy"})
    environment: str = Field(..., json_schema_extra={"example": "development"})
    version: str = Field(..., json_schema_extra={"example": "0.1.0"})
    timestamp: float = Field(..., json_schema_extra={"example": 1700000000.0})
    database: Dict[str, Any]
    redis: Dict[str, Any]


@router.get(
    "/health",
    response_model=SystemHealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Detailed Health Status of Platform Dependencies"
)
async def get_health_status(
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis_client)
) -> SystemHealthResponse:
    """
    Performs live connectivity checks against PostgreSQL (PostGIS) and Redis cache.
    Returns composite system health status.
    """
    db_status = {"connected": False, "postgis_available": False, "latency_ms": None}
    redis_status = {"connected": False, "latency_ms": None}

    # Check DB
    try:
        t0 = time.perf_counter()
        result = await db.execute(text("SELECT PostGIS_Full_Version();"))
        postgis_ver = result.scalar()
        t1 = time.perf_counter()
        db_status["connected"] = True
        db_status["postgis_available"] = bool(postgis_ver)
        db_status["version"] = postgis_ver
        db_status["latency_ms"] = round((t1 - t0) * 1000, 2)
    except Exception as e:
        # Graceful fallback if database service is starting or unavailable
        db_status["error"] = str(e)

    # Check Redis
    try:
        t0 = time.perf_counter()
        redis_pong = await redis.ping()
        t1 = time.perf_counter()
        redis_status["connected"] = bool(redis_pong)
        redis_status["latency_ms"] = round((t1 - t0) * 1000, 2)
    except Exception as e:
        redis_status["error"] = str(e)

    overall_status = "healthy" if (db_status["connected"] and redis_status["connected"]) else "degraded"

    return SystemHealthResponse(
        status=overall_status,
        environment=settings.ENVIRONMENT,
        version=settings.VERSION,
        timestamp=time.time(),
        database=db_status,
        redis=redis_status
    )


@router.get("/ping", summary="Basic Liveness Probe")
async def ping() -> Dict[str, str]:
    return {"message": "pong", "app": settings.PROJECT_NAME}
