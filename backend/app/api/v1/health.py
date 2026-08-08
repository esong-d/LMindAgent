from fastapi import APIRouter, Request, Response

from app.core.errors import ok
from app.core.config import get_settings

settings = get_settings()

router = APIRouter()


@router.get("/health")
async def health_check(
    request: Request
):
    """健康检查"""
    return ok(
        data={
            "status": "ok",
            "message": "Server is running",
            "Name": settings.project_name,
            "version": settings.project_version,
            "description": settings.project_description,
            "request_id": request.state.request_id,
        }
    )