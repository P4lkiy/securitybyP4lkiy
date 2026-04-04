from models import MonitoringSession
from .schemas import MonitoringResponse, MonitoringStatus
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

async def activate_monitoring(db: AsyncSession, user_id: int):
    active = await db.execute(select(MonitoringSession).where(MonitoringSession.is_active == True))
    result = active.scalar_one_or_none()
    if result:
        return None
    active_session = MonitoringSession(
        activated_by=user_id,
    )
    db.add(active_session)
    await db.commit()
    await db.refresh(active_session)
    return active_session

async def deactivate_monitoring(db: AsyncSession, user_id: int):
    result = await db.execute(select(MonitoringSession).where(MonitoringSession.is_active == True))
    active_session = result.scalar_one_or_none()
    if not active_session:
        return None
    
    active_session.deactivated_by = user_id
    active_session.is_active = False
    active_session.deactivated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(active_session)
    return active_session


async def get_monitoring_status(db: AsyncSession):
    result = await db.execute(select(MonitoringSession).where(MonitoringSession.is_active == True))
    session = result.scalar_one_or_none()
    return {"is_active": session is not None}