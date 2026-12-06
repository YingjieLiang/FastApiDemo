from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.task import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="服务健康检查")
def health_check() -> HealthResponse:
    """Return service health metadata."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=settings.app_version,
    )
