from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from .service import activate_monitoring, deactivate_monitoring, get_monitoring_status
from .schemas import MonitoringStatus, MonitoringResponse
from sqlalchemy.ext.asyncio import AsyncSession
from core.dependencies import get_db, get_current_user
from models.monitoring import MonitoringSession
from models.user import User
from workers.notifications import send_to_all_users

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])

@router.post("/active", response_model=MonitoringResponse, status_code=201)
async def monitor_activation(background_tasks:BackgroundTasks, db: AsyncSession = Depends(get_db), user:User = Depends(get_current_user)):
    result = await activate_monitoring(db=db, user_id=user.id)
    if not result:
        raise HTTPException(status_code=402, detail="Monitoring is already activated")
    background_tasks.add_task(send_to_all_users, "Охрана активирована")
    return result

@router.post("/deactivate", response_model=MonitoringResponse, status_code=200)
async def monitor_deactivation(background_tasks:BackgroundTasks, db: AsyncSession = Depends(get_db), user:User = Depends(get_current_user)):
    result = await deactivate_monitoring(db=db, user_id=user.id)
    if not result:
        raise HTTPException(status_code=402, detail="No active monitorings")
    background_tasks.add_task(send_to_all_users, "Охрана дективирована")
    return result

@router.get("/status", response_model=MonitoringStatus)
async def check_monitoring_status(db:AsyncSession = Depends(get_db)):
    return await get_monitoring_status(db=db)