import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from database import Base
from main import app
from core.dependencies import get_db
from config import settings
from core.limiter import limiter
from unittest.mock import AsyncMock, patch, MagicMock

mock_redis = AsyncMock()
mock_redis.enqueue_job = AsyncMock()

patch('features.monitoring.router.send_to_all_users', new=AsyncMock()).start()
patch('features.events.router.send_to_all_users', new=AsyncMock()).start()

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def override_get_db():
    async with TestSessionLocal() as db:
        yield db

@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    limiter.enabled = False
    app.state.redis = mock_redis 
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    limiter.enabled = False

@pytest_asyncio.fixture
async def client():
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()

@pytest_asyncio.fixture
async def owner_token(client: AsyncClient):
    await client.post("/auth/register/admin", json={
        "email": "admin@test.com",
        "name": "Admin",
        "password": "password123",
        "secret_code": settings.owner_secret_code
    })
    response = await client.post("/auth/login", data={
        "username": "admin@test.com",
        "password": "password123"
    })
    return response.json()["access_token"]

@pytest_asyncio.fixture
async def user_token(client: AsyncClient):
    await client.post("/auth/register/admin", json={
        "email": "admin@test.com",
        "name": "Admin",
        "password": "password123",
        "secret_code": settings.owner_secret_code
    })

    response = await client.post("/auth/login", data={
        "username": "admin@test.com",
        "password": "password123"
    })
    admin_access_token =  response.json()["access_token"]

    await client.post("/auth/users/invite", json={
        "telegram_id": 12345678,
        "role": "member",
    },
    headers={
        "Authorization": f"Bearer {admin_access_token}"
        },)
    
    user = await client.post("/auth/register/telegram", json={
                    "telegram_id": 12345678,
                    "name": "name",
                    "telegram_nickname": "telegram_nickname"
                })

    return user.json()["access_token"]