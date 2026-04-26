from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from fastapi.security import OAuth2PasswordRequestForm
from .service import create_invited_user, delete_user, user_register_by_admin,get_users, telegram_auth, get_user_by_email, get_user_by_id, get_user_by_telegramid , broadcast_message
from .schemas import Token, UserResponse, UserCreateAdmin, UserCreateTelegram, UserInvite, BroadcastSchema
from sqlalchemy.ext.asyncio import AsyncSession
from core.dependencies import get_db, get_current_owner, get_current_user
from core.security import verify_password, create_access_token
from models import User
from core.limiter import limiter


router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register/admin",  response_model=UserResponse, status_code=201)
@limiter.limit("3/minute")
async def user_registration_for_admin(request: Request, user: UserCreateAdmin, db: AsyncSession = Depends(get_db)):
    db_user = await user_register_by_admin(user=user, db=db)
    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid secret code or email already exists")
    return db_user



@router.post("/register/telegram",  response_model=Token, status_code=201)
async def user_auth_by_telegram(user: UserCreateTelegram, db: AsyncSession = Depends(get_db)):
    db_user = await telegram_auth(user=user, db=db)
    if not db_user:
        raise HTTPException(status_code=403, detail="Access denied")
    token = create_access_token(user_id=db_user.id, expires_delta=5256000)
    return {"access_token": token, "token_type":"bearer"}
    

@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
async def user_login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    db_user = await get_user_by_email(email=form_data.username, db=db)
    if not db_user:
        raise HTTPException(status_code=401, detail="Email or password is not correct")
    if not verify_password(plain_password=form_data.password, hashed_password=db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Email or password is not correct")
    token = create_access_token(user_id=db_user.id)
    return {"access_token": token, "token_type":"bearer"}



@router.get("/user/{user_id}")
async def user_by_id_get(user_id: int, db: AsyncSession = Depends(get_db), owner = Depends(get_current_owner)):
    user = await get_user_by_id(id=user_id, db=db)
    if not user:
        raise HTTPException(status_code=404, detail="User didnt found, or you are not owner")
    return user

@router.get("/user/telegram/{telegram_id}")
async def user_by_telegram_id_get(telegram_id: int, db: AsyncSession = Depends(get_db), owner = Depends(get_current_owner)):
    user = await get_user_by_telegramid(telegram_id=telegram_id, db=db)
    if not user:
        raise HTTPException(status_code=404, detail="User didnt found, or you are not owner")
    return user

@router.get("/users")
async def users_get( db: AsyncSession = Depends(get_db), owner = Depends(get_current_owner)):
    return await get_users(db=db)

@router.delete("/user/{user_id}")
async def user_delete(user_id: int, db: AsyncSession = Depends(get_db), owner = Depends(get_current_owner)):
    user = await delete_user(db=db, user_id=user_id, current_user_id=owner.id)
    if user is None:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    if not user:
        raise HTTPException(status_code=404, detail="User didnt found, or you are not a owner")
    return {"messege":"Deleted"}

@router.post("/users/invite", response_model=UserResponse, status_code=201)
async def invite_user(user: UserInvite, db: AsyncSession = Depends(get_db), owner=Depends(get_current_owner)):
    db_user = await create_invited_user(db=db, telegram_id=user.telegram_id, role=user.role)
    if not db_user:
        raise HTTPException(status_code=400, detail="User already exists")
    return db_user

@router.get("/users/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/broadcast")
async def broadcast(
    data: BroadcastSchema,
    background_tasks: BackgroundTasks,
    owner: User = Depends(get_current_owner)
):
    background_tasks.add_task(broadcast_message, data.text)
    return {"message": "Broadcast sent"}