import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.infrastructure.database.session import db_manager, init_db, close_db


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session", autouse=True)
async def setup_database():
    db_manager.init()
    await db_manager.create_all()
    yield
    await db_manager.drop_all()
    await db_manager.close()


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def db_session():
    async with db_manager.session() as session:
        yield session
