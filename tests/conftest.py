import pytest
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from api.main import app
from api.deps import get_db
from db.models import Base

# In-memory SQLite engine for FastAPI test client dependency override
TEST_SQLITE_URL = "sqlite+aiosqlite:///:memory:"

test_async_engine = create_async_engine(TEST_SQLITE_URL, echo=False)
TestingSessionLocal = async_sessionmaker(
    bind=test_async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Override get_db dependency for tests using in-memory SQLite.
    """
    async with test_async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """
    Fixture providing an async HTTP client for FastAPI endpoint testing.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


@pytest.fixture
async def admin_headers(async_client: AsyncClient) -> dict:
    """
    Fixture providing authorization headers for an Admin user.
    """
    email = "admin_test@fleet-ai.com"
    password = "AdminPass123!"
    await async_client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Admin User", "role": "ADMIN"}
    )
    res = await async_client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def dispatcher_headers(async_client: AsyncClient) -> dict:
    """
    Fixture providing authorization headers for a Dispatcher user.
    """
    email = "dispatcher_test@fleet-ai.com"
    password = "DispatcherPass123!"
    await async_client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Dispatcher User", "role": "DISPATCHER"}
    )
    res = await async_client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

