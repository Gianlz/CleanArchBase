import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.config.settings import settings


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_root(client: AsyncClient):
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "FastAPI Production"
    assert "version" in data


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "database" in data


@pytest.mark.asyncio
async def test_liveness(client: AsyncClient):
    response = await client.get("/api/v1/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "alive"


@pytest.mark.asyncio
async def test_readiness_without_token(client: AsyncClient):
    response = await client.get("/api/v1/health/ready")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_readiness_with_invalid_token(client: AsyncClient):
    response = await client.get("/api/v1/health/ready", headers={"X-Admin-Token": "invalid-token"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_readiness_with_valid_token(client: AsyncClient):
    response = await client.get(
        "/api/v1/health/ready", headers={"X-Admin-Token": settings.admin_token}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


@pytest.mark.asyncio
async def test_not_found(client: AsyncClient):
    response = await client.get("/api/v1/nonexistent")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_cors_headers(client: AsyncClient):
    response = await client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" in response.headers


@pytest.mark.asyncio
async def test_request_id_header(client: AsyncClient):
    response = await client.get("/api/v1/health/live")
    assert "x-request-id" in response.headers
