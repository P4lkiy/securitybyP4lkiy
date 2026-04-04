from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from .service import get_media_by_event, get_media_by_id, upload_media
from .schemas import MediaResponse, MediaCreate
from core.dependencies import get_db, get_current_user, get_current_device


router = APIRouter(prefix="/media", tags=["Media"])

@router.post("/upload", response_model=MediaResponse, status_code=201)
async def media_upload(media: MediaCreate, db:AsyncSession = Depends(get_db), device=Depends(get_current_device)):
    return await upload_media(media=media, db=db)

@router.get("/event/{event_id}")
async def media_get_by_event_id(event_id:int, db:AsyncSession = Depends(get_db), user = Depends(get_current_user)):
    result = await get_media_by_event(event_id=event_id, db=db)
    if not result:
        raise HTTPException(status_code=404, detail="No media found")
    return result

@router.get("/{media_id}")
async def media_get_by_media_id(media_id:int, db:AsyncSession = Depends(get_db), user = Depends(get_current_user)):
    result = await get_media_by_id(media_id=media_id, db=db)
    if not result:
        raise HTTPException(status_code=404, detail="No media found")
    return result