from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import redis
from app.config import settings
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


class HealthResponse(BaseModel):
    status: str
    version: str
    services: dict


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint for monitoring and integration."""
    services = {
        "api": "healthy",
        "claude_api": "configured",
        "redis": "checking...",
        "database": "checking...",
    }

    try:
        redis_client = redis.from_url(settings.redis_url)
        redis_client.ping()
        services["redis"] = "healthy"
    except Exception as e:
        logger.warning(f"Redis check failed: {e}")
        services["redis"] = "unhealthy"

    return HealthResponse(
        status="healthy",
        version=settings.api_version,
        services=services
    )


@router.get("/status")
async def status():
    """Detailed status endpoint."""
    return {
        "service": settings.api_title,
        "version": settings.api_version,
        "debug": settings.debug,
        "claude_model": settings.claude_model,
    }