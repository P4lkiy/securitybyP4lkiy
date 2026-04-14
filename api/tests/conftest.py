import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from database import Base
from main import app
from core.dependencies import get_db
from config import settings
from core.limiter import limiter

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def override_get_db():
    async with TestSessionLocal() as db:
        yield db

@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    limiter.enabled = False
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