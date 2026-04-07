import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from config import settings
from aiogram.fsm.storage.redis import RedisStorage
from handlers.auth import router as auth_router
from handlers.monitoring import router as monitoring_router
from handlers.events import router as events_router
from handlers.settings import router as settings_router

logging.basicConfig(level=logging.INFO)

async def main():
    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    storage = RedisStorage.from_url(settings.redis_url)
    dp = Dispatcher(storage=storage)
    
    dp.include_router(auth_router)
    dp.include_router(monitoring_router)
    dp.include_router(events_router)
    dp.include_router(settings_router)
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())