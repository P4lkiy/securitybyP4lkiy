from fastapi import APIRouter, Depends, HTTPException, Request
from .schemas import EventConfirm, EventResponse, EventCreate
from .service import create_event, confirm_event, get_events, get_event_by_id, delete_old_events
from sqlalchemy.ext.asyncio import AsyncSession
from core.dependencies import get_current_owner, get_db, get_current_user, get_current_device
from models import User, Device
from features.monitoring.service import get_monitoring_status

router = APIRouter(prefix="/events", tags=["Events"])

@router.post("", response_model=EventResponse, status_code=201)
async def event_create(request: Request, event: EventCreate, db: AsyncSession = Depends(get_db), device: Device = Depends(get_current_device)):
    result = await create_event(db=db, event=event, deviceid=device.id)
    monitoring = await get_monitoring_status(db=db)
    if monitoring:
        await request.app.state.redis.enqueue_job(
            'notify_sensor_event',
            result.id,
            1
        )
    return result


@router.get("")
async def events_get(db:AsyncSession = Depends(get_db), user = Depends(get_current_user)):
    return await get_events(db=db)

@router.get("/{event_id}")
async def event_get_by_id(event_id:int, db:AsyncSession = Depends(get_db), user = Depends(get_current_user)):
    result = await get_event_by_id(db=db, event_id=event_id)
    if not result:
        raise HTTPException(status_code=401, detail="Event didnt found")
    return result

@router.post("/{event_id}/confirm", response_model=EventConfirm, status_code=201)
async def event_confirm(event_id:int, db:AsyncSession = Depends(get_db), user:User = Depends(get_current_user)):
    result = await confirm_event(db=db, event_id=event_id, user_id=user.id)
    if not result:
        raise HTTPException(status_code=401, detail="Event didnt found")
    return {"message": "confirmed"}

@router.delete("/cleanup")
async def ebents_old_delete(db: AsyncSession = Depends(get_db), user = Depends(get_current_owner)):
    return await delete_old_events(db=db)