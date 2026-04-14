from httpx import AsyncClient

async def test_create_device(client: AsyncClient, owner_token: str):
    response = await client.post(
        "/device/register",
        json={"name": "Test Camera"},
        headers={"Authorization": f"Bearer {owner_token}"},
        )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Camera"
    assert "token" in data
    assert data["is_online"] == False

async def test_get_devices(client: AsyncClient, owner_token: str):
    await client.post(
        "/device/register",
        json={"name": "Test Camera"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    response = await client.get(
        "/device",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data[0]["name"] == "Test Camera"
    assert len(data) == 1
    assert data[0]["token"]

async def test_delete_device(client: AsyncClient, owner_token: str):
    device = await client.post(
        "/device/register",
        json={"name": "Test Camera"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    response = await client.delete(
        f"/device/{device.json()['id']}",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert response.status_code == 200
    
async def test_create_device_not_owner(client: AsyncClient):
    response = await client.post(
        "/device/register",
        json={"name": "Test Camera"},
        )
    assert response.status_code == 401
