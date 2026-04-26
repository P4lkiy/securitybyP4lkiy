from models import User
from .schemas import UserCreateAdmin, UserCreateTelegram
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.security import hash_password
from sqlalchemy import delete as sql_delete
from models.monitoring import MonitoringSession
from models.event import Event
from config import settings
from core.telegram import send_to_all_users


async def telegram_auth(db: AsyncSession, user: UserCreateTelegram ):
    result = await db.execute(select(User).where(User.telegram_id == user.telegram_id))
    existing_user = result.scalar_one_or_none()
    
    if not existing_user:
        return None  # не в списке → отказ
    
    # обновляем nickname если изменился
    existing_user.name = user.name
    existing_user.telegram_nickname = user.telegram_nickname
    
    await db.commit()
    await db.refresh(existing_user)
    return existing_user

async def user_register_by_admin(db: AsyncSession, user: UserCreateAdmin):
    if user.secret_code != settings.owner_secret_code:
        return None

    result = await db.execute(select(User).where(User.email == user.email))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        return None
    hashed = hash_password(user.password)
    db_user = User(
        email=user.email,
        name=user.name,
        hashed_password=hashed,
        role="owner",
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def create_invited_user(db: AsyncSession, telegram_id: int, role: str = "member"):
    result = await db.execute(select(User).where(User.telegram_id == telegram_id))
    existing = result.scalar_one_or_none()
    if existing:
        return None
    db_user = User(
        telegram_id=telegram_id,
        name="",
        role=role,
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()

async def get_user_by_id(db: AsyncSession, id: int):
    result = await db.execute(select(User).where(User.id == id))
    return result.scalar_one_or_none()

async def get_user_by_telegramid(db: AsyncSession, telegram_id: int):
    result = await db.execute(select(User).where(User.telegram_id == telegram_id))
    return result.scalar_one_or_none()

async def get_users(db: AsyncSession):
    result = await db.execute(select(User))
    return result.scalars().all()

async def delete_user(db: AsyncSession, user_id: int, current_user_id: int):
    if user_id == current_user_id:
        return None
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        return False
    
    await db.execute(
        sql_delete(MonitoringSession).where(
            (MonitoringSession.activated_by == user_id) |
            (MonitoringSession.deactivated_by == user_id)
        )
    )

    await db.execute(
        sql_delete(Event).where(Event.confirmed_by == user_id)
    )

    await db.delete(user)
    await db.commit()
    return True

async def get_users_with_telegram(db: AsyncSession):
    result = await db.execute(
        select(User).where(User.telegram_id != None)
    )
    return result.scalars().all()

async def broadcast_message(text: str):
    await send_to_all_users(text)