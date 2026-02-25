from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.logging import get_logger
from app.infrastructure.database.session import get_db

logger = get_logger(__name__)


async def get_db_session(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> AsyncGenerator[AsyncSession, None]:
    try:
        yield db
        await db.commit()
    except Exception:
        await db.rollback()
        raise


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")
