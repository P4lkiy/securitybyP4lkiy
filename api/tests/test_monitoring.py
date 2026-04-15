from httpx import AsyncClient

async def test_monitor_activation(client: AsyncClient, user_token: str):
    response = await client.post(
        "/monitoring/active",
        headers={"Authorization": f"Bearer {user_token}"},
        )
    assert response.status_code == 201
    assert response.json()["activated_at"]
    assert response.json()["activated_by"]
    assert response.json()["is_active"]

async def test_monitor_deactivation(client: AsyncClient, user_token: str):
    await client.post(
        "/monitoring/active",
        headers={"Authorization": f"Bearer {user_token}"},
        )
    response = await client.post(
        "/monitoring/deactivate",
        headers={"Authorization": f"Bearer {user_token}"},
        )
    assert response.status_code == 200
    assert response.json()["activated_at"]
    assert response.json()["activated_by"]
    assert response.json()["is_active"] == False
    assert response.json()["deactivated_by"]
    assert response.json()["deactivated_at"]

    
async def test_monitor_status(client: AsyncClient):
    response = await client.get(
        "/monitoring/status",
        )
    assert response.status_code == 200
    assert response.json()["is_active"] == False

async def test_monitor_activation_two(client: AsyncClient, user_token: str):
    await client.post(
        "/monitoring/active",
        headers={"Authorization": f"Bearer {user_token}"},
        )
    response = await client.post(
        "/monitoring/active",
        headers={"Authorization": f"Bearer {user_token}"},
        )
    assert response.status_code == 400
    