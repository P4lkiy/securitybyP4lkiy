# core/telegram.py
import httpx
from config import settings
from database import AsyncSessionLocal
from sqlalchemy import select

TELEGRAM_API = f"https://api.telegram.org/bot{settings.telegram_bot_token}"

async def send_telegram_message(chat_id: int, text: str):
    async with httpx.AsyncClient() as client:
        await client.post(f"{TELEGRAM_API}/sendMessage", json={
            "chat_id": chat_id,
            "text": text
        })

async def send_to_all_users(text: str):
    from models.user import User  # ← локальный импорт чтобы избежать circular import
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(User).where(User.telegram_id.isnot(None))
        )
        users = result.scalars().all()
    for user in users:
        await send_telegram_message(chat_id=user.telegram_id, text=text)