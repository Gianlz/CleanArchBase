from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.session import get_db

router = APIRouter(tags=["Health"])


async def verify_admin_token(x_admin_token: Annotated[str, Header()]):
    from app.config.settings import settings

    if x_admin_token != settings.admin_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin token",
        )
    return True


@router.get(
    "/health",
    name="health:check",
    status_code=status.HTTP_200_OK,
)
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        database_status = "healthy"
    except Exception:
        database_status = "unhealthy"

    return {
        "status": "healthy",
        "database": database_status,
    }


@router.get(
    "/health/live",
    name="health:liveness",
    status_code=status.HTTP_200_OK,
)
async def liveness():
    return {"status": "alive"}


@router.get(
    "/health/ready",
    name="health:readiness",
    status_code=status.HTTP_200_OK,
)
async def readiness(
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(verify_admin_token),
):
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception:
        return {"status": "not ready"}, status.HTTP_503_SERVICE_UNAVAILABLE
