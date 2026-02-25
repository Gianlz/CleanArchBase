import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.infrastructure.database.session import db_manager


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def db_session():
    async with db_manager.session() as session:
        yield session
