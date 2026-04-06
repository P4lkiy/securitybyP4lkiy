from models import Event
from .schemas import EventCreate, EventConfirm, EventResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from datetime import datetime, timezone, timedelta
from core.redis import redis_client

async def create_event(db: AsyncSession, event: EventCreate, deviceid:int):
    event_db = Event(
        type=event.type,
        device_id=deviceid,
    )
    db.add(event_db)
    await db.commit()
    await db.refresh(event_db)
    return event_db

async def get_events(db: AsyncSession):
    result = await db.execute(select(Event))
    return result.scalars().all()

async def get_event_by_id(db: AsyncSession, event_id:int):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    return event

async def confirm_event(db:AsyncSession, user_id: int, event_id:int):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        return None
    await db.execute(
        update(Event)
        .where(Event.is_confirmed == False)
        .values(
            is_confirmed=True,
            confirmed_by=user_id,
            confirmed_at=datetime.now(timezone.utc)
        )
    )
    await db.commit()

    await redis_client.delete("notification:cooldown")

    return event

async def delete_old_events(db:AsyncSession):
    month_ago = datetime.now(timezone.utc) - timedelta(days=30)
    await db.execute(delete(Event).where(Event.created_at < month_ago))
    await db.commit()
    return True