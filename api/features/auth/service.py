from models import User
from .schemas import UserCreateAdmin, UserCreateTelegram
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.security import hash_password



async def telegram_auth(db: AsyncSession, user: UserCreateTelegram ):
    result = await db.execute(select(User).where(User.telegram_id == user.telegram_id))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        return existing_user
    db_user = User(
        telegram_id=user.telegram_id,
        name=user.name,
        telegram_nickname=user.telegram_nickname,
        role="member",
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def user_register_by_admin(db: AsyncSession, user: UserCreateAdmin):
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

async def delete_user(db: AsyncSession, user_id: int):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        return False
    await db.delete(user)
    await db.commit()
    return True

async def get_users_with_telegram(db: AsyncSession):
    result = await db.execute(
        select(User).where(User.telegram_id != None)
    )
    return result.scalars().all()