from models import Device
from .schemas import DeviceCreate
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
import secrets

async def device_create(db: AsyncSession, device: DeviceCreate, owner_id: int):
    device_db = Device(
        name = device.name,
        token = secrets.token_hex(32),
        owner_id = owner_id
    )
    db.add(device_db)
    await db.commit()
    await db.refresh(device_db)
    return device_db

async def get_devices(db: AsyncSession):
    result = await db.execute(select(Device))
    return result.scalars().all()

async def get_device_by_id(db: AsyncSession, device_id: int):
    result = await db.execute(select(Device).where(Device.id == device_id))
    return result.scalar_one_or_none()

async def ping_device(db: AsyncSession, device_token: str):
    result = await db.execute(select(Device).where(Device.token == device_token))
    device_db = result.scalar_one_or_none()
    if not device_db:
        return None
    device_db.is_online = True
    device_db.last_seen = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(device_db)
    return device_db

async def delete_device(db: AsyncSession, device_id: int):
    result = await db.execute(select(Device).where(Device.id == device_id))
    device_db = result.scalar_one_or_none()
    if not device_db:
        return False
    await db.delete(device_db)
    await db.commit()
    return True