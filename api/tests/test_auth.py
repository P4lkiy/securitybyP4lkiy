from httpx import AsyncClient
from config import settings

async def test_register_admin_success(client: AsyncClient):
    response = await client.post("/auth/register/admin", json={
        "email": "admin@test.com",
        "name": "Admin",
        "password": "password123",
        "secret_code": settings.owner_secret_code
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "admin@test.com"
    assert data["role"] == "owner"

async def test_register_admin_wrong_secret(client: AsyncClient):
    response = await client.post("/auth/register/admin", json={
        "email": "admin@test.com",
        "name": "Admin",
        "password": "password123",
        "secret_code": "wrong_secret"
    })
    assert response.status_code == 400

async def test_login_success(client: AsyncClient):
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
    assert response.status_code == 200
    assert "access_token" in response.json()

async def test_login_wrong_password(client: AsyncClient):
    await client.post("/auth/register/admin", json={
        "email": "admin@test.com",
        "name": "Admin",
        "password": "password123",
        "secret_code": settings.owner_secret_code
    })
    response = await client.post("/auth/login", data={
        "username": "admin@test.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401