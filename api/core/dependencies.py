from database import AsyncSessionLocal
from fastapi import Depends, HTTPException, Header
from fastapi.security import OAuth2PasswordBearer
from .security import decode_access_token
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.user import User
from models import Device

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_db():
    async with AsyncSessionLocal() as db:
        yield db


async def get_current_user(token: str = Depends(oauth2_schema), db: AsyncSession = Depends(get_db)):
    payload = decode_access_token(token=token)
    if not payload:
        raise HTTPException(status_code=401, detail="Not token update")
    user_id = payload.get("user_id")
    from models import User
    query = await db.execute(select(User).where(User.id == user_id))
    user = query.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User didnt found")
    return user

async def get_current_owner(current_user: User = Depends(get_current_user)):
    if current_user.role != "owner":
        raise HTTPException(status_code=403, detail="Access denied — owner only")
    return current_user

async def get_current_device(x_device_token: str = Header(...), db:AsyncSession = Depends(get_db)):
    result = await db.execute(select(Device).where(Device.token == x_device_token))
    device = result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=401, detail="Invalid device token")
    return device