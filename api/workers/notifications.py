from config import settings
from database import AsyncSessionLocal
from features.events.service import get_event_by_id
from arq.connections import RedisSettings
from core.redis import redis_client
from features.media.service import get_media_by_event
from features.devices.service import get_device_by_id
from core.telegram import send_to_all_users


async def notify_all_users(ctx, text: str):
    await send_to_all_users(text)


async def notify_sensor_event(ctx, event_id: int, attempt: int = 1):
    cooldown_key = "notification:cooldown"
    cooldown = await redis_client.get(cooldown_key)

    if cooldown and attempt == 1:
        return
    
    async with AsyncSessionLocal() as db:
        event = await get_event_by_id(db=db, event_id=event_id)
        if not event:
            return
        if event.is_confirmed:
            return
    
    
        device = await get_device_by_id(db=db, device_id=event.device_id)
        device_name = device.name if device else f"Устройство {event.device_id}"

        media_files = await get_media_by_event(event_id=event_id, db=db)
    
    # формируем текст
    text = f"Внимание! Сработал датчик: {event.type}\nУстройство: {device_name}"
    
    # добавляем ссылки на медиа
    for media in media_files:
        if media.type == "photo":
            text += f"\nФото: {media.url}"
        elif media.type == "video":
            text += f"\nВидео: {media.url}"
    
    text += f"\nПодтвердите: /confirm"

    await send_to_all_users(text)

    if attempt == 1:
        await redis_client.set(cooldown_key, "1", ex=300)
    
    if attempt < 10:
        await ctx['redis'].enqueue_job(
            'notify_sensor_event',
            event_id,
            attempt + 1,
            _defer_by=30
        )

class WorkerSettings:
    functions = [notify_all_users, notify_sensor_event]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)