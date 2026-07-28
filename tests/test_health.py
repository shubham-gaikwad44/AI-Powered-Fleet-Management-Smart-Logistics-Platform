import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_root_endpoint(async_client: AsyncClient):
    """
    Test the root endpoint returns correct system info.
    """
    response = await async_client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "title" in data
    assert "version" in data
    assert data["health"] == "/health"


@pytest.mark.asyncio
async def test_ping_endpoint(async_client: AsyncClient):
    """
    Test the basic liveness ping endpoint.
    """
    response = await async_client.get("/ping")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "pong"


@pytest.mark.asyncio
async def test_health_endpoint_schema(async_client: AsyncClient):
    """
    Test the health check endpoint returns correct schema.
    """
    response = await async_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "environment" in data
    assert "database" in data
    assert "redis" in data
