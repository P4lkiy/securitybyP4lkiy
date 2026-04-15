from httpx import AsyncClient

async def test_create_event_with_active_monitoring(client: AsyncClient, user_token: str, owner_token: str):
    # регистрируем устройство
    device = await client.post(
        "/device/register",
        json={"name": "Test Camera"},
        headers={"Authorization": f"Bearer {owner_token}"}
    )
    device_token = device.json()["token"]

    # активируем мониторинг
    await client.post(
        "/monitoring/active",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    # создаём событие
    response = await client.post(
        "/events",
        json={"type": "motion"},
        headers={"X-Device-Token": device_token}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["type"] == "motion"
    assert data["is_confirmed"] == False

async def test_create_event_without_monitoring(client: AsyncClient, owner_token: str):
    device = await client.post(
        "/device/register",
        json={"name": "Test Camera"},
        headers={"Authorization": f"Bearer {owner_token}"}
    )
    device_token = device.json()["token"]

    response = await client.post(
        "/events",
        json={"type": "motion"},
        headers={"X-Device-Token": device_token}
    )
    assert response.status_code == 403

async def test_get_events(client: AsyncClient, user_token: str, owner_token: str):
    device = await client.post(
        "/device/register",
        json={"name": "Test Camera"},
        headers={"Authorization": f"Bearer {owner_token}"}
    )
    device_token = device.json()["token"]

    await client.post(
        "/monitoring/active",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    await client.post(
        "/events",
        json={"type": "motion"},
        headers={"X-Device-Token": device_token}
    )

    response = await client.get(
        "/events",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["type"] == "motion"

async def test_confirm_event(client: AsyncClient, user_token: str, owner_token: str):
    device = await client.post(
        "/device/register",
        json={"name": "Test Camera"},
        headers={"Authorization": f"Bearer {owner_token}"}
    )
    device_token = device.json()["token"]

    await client.post(
        "/monitoring/active",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    event = await client.post(
        "/events",
        json={"type": "motion"},
        headers={"X-Device-Token": device_token}
    )
    event_id = event.json()["id"]

    response = await client.post(
        f"/events/{event_id}/confirm",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 201
    assert response.json()["message"] == "confirmed"