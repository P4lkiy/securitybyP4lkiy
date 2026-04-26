import httpx
from config import settings

class APIClient:
    def __init__(self, token: str = None):
        self.base_url = settings.api_url
        self.token = token
    
    def _headers(self):
        if self.token:
            return {"Authorization": f"Bearer {self.token}"}
        return {}
    
    # AUTH
    async def register_telegram(self, telegram_id: int, name: str, telegram_nickname: str) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/auth/register/telegram",
                json={
                    "telegram_id": telegram_id,
                    "name": name,
                    "telegram_nickname": telegram_nickname
                }
            )
            return response.json()
    
    # MONITORING
    async def get_monitoring_status(self) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/monitoring/status",
                headers=self._headers()
            )
            return response.json()
    
    async def activate_monitoring(self) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/monitoring/active",
                headers=self._headers()
            )
            return response.json()
    
    async def deactivate_monitoring(self) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/monitoring/deactivate",
                headers=self._headers()
            )
            return response.json()
    
    # EVENTS
    async def get_events(self) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/events",
                headers=self._headers()
            )
            return response.json()
    
    async def _confirm_event(self, event_id: int) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/events/{event_id}/confirm",
                headers=self._headers()
            )
            return response.json()
        
    async def confirm_all_events(self):
        events = await self.get_events()
        if not isinstance(events, list) or not events:
            return False
        unconfirmed = [e for e in events if not e["is_confirmed"]]
        if not unconfirmed:
            return False
        await self._confirm_event(event_id=unconfirmed[-1]["id"])
        return True
    
    async def invite_user(self, telegram_id: int, role: str = "member"):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/auth/users/invite",
                json={"telegram_id": telegram_id, "role": role},
                headers=self._headers()
            )
            return response.json()

    async def get_me(self):
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/auth/users/me",
                headers=self._headers()
            )
            return response.json()

    async def get_users(self):
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/auth/users",
                headers=self._headers()
            )
        return response.json()
    

    async def delete_user(self, user_id: int):
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/auth/user/{user_id}",
                headers=self._headers()
            )
            return response.json()
        
    async def broadcast(self, text: str):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/auth/broadcast",
                json={"text": text},
                headers=self._headers()
            )
            return response.json()