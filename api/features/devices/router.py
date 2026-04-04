from fastapi import APIRouter, Depends, HTTPException
from .service import device_create, delete_device, get_device_by_id, get_devices, ping_device
from .schemas import DeviceResponse, DeviceCreate, DevicePing
from sqlalchemy.ext.asyncio import AsyncSession
from core.dependencies import get_db, get_current_owner
from models.user import User

router = APIRouter(prefix="/device", tags=["Devices"])

@router.post("/register", response_model=DeviceResponse, status_code=201)
async def device_register(device: DeviceCreate, db: AsyncSession = Depends(get_db), owner:User = Depends(get_current_owner)):
    new_device = await device_create(db=db, device=device, owner_id=owner.id)
    return new_device

@router.get("")
async def devices_get(db: AsyncSession = Depends(get_db), owner = Depends(get_current_owner)):
    return await get_devices(db=db)


@router.get("/{device_id}")
async def device_get_by_id(device_id: int, db: AsyncSession = Depends(get_db), owner = Depends(get_current_owner)):
    result = await get_device_by_id(device_id=device_id, db=db)
    if not result:
        raise HTTPException(status_code=404, detail="Device didnt found, or you are not owner")
    return result

@router.delete("/{device_id}")
async def device_delete_by_id(device_id: int, db: AsyncSession = Depends(get_db), owner = Depends(get_current_owner)):
    result = await delete_device(device_id=device_id, db=db)
    if not result:
        raise HTTPException(status_code=404, detail="Device didnt found, or you are not owner")
    return {"messege": "deleted"}

@router.post("/ping")
async def device_ping(ping: DevicePing, db: AsyncSession = Depends(get_db)):
    result = await ping_device(db=db, device_token=ping.token)
    if not result:
        raise HTTPException(status_code=404, detail="Device not found")
    return {"status": f"{ping.status}"}
