from sqlalchemy.ext.asyncio import AsyncSession
from models import Media
from .schemas import MediaResponse, MediaCreate
from sqlalchemy import select
from datetime import datetime, timezone

async def upload_media(media: MediaCreate, db:AsyncSession):
    media_db = Media(
        event_id=media.event_id,
        url=media.url,
        type=media.type,
    )
    db.add(media_db)
    await db.commit()
    await db.refresh(media_db)
    return media_db

async def get_media_by_event(event_id: int, db:AsyncSession):
    result = await db.execute(select(Media).where(Media.event_id == event_id))
    return result.scalars().all()

async def get_media_by_id(media_id:int, db:AsyncSession):
    result = await db.execute(select(Media).where(Media.id == media_id))
    return result.scalar_one_or_none()
    

