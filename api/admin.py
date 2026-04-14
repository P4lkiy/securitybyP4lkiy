from sqladmin import ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from core.security import verify_password
from database import AsyncSessionLocal
from sqlalchemy import select
from models.user import User
from models.device import Device
from models.event import Event
from models.media import Media
from models.monitoring import MonitoringSession
from config import settings

class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        email = form.get("username")
        password = form.get("password")
        
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(User).where(User.email == email, User.role == "owner")
            )
            user = result.scalar_one_or_none()
        
        if not user:
            return False
        if not verify_password(password, user.hashed_password):
            return False
        
        request.session.update({"admin": True})
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return request.session.get("admin", False)

authentication_backend = AdminAuth(secret_key=settings.secret_key)


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.name, User.email, User.telegram_id, User.role, User.is_active, User.created_at]
    column_searchable_list = [User.name, User.email, User.telegram_id]
    column_sortable_list = [User.id, User.created_at, User.role]
    name = "Пользователь"
    name_plural = "Пользователи"
    icon = "fa-solid fa-users"

    # только просмотр и удаление
    can_create = True
    can_edit = True
    can_delete = True

    form_create_rules = ["telegram_id", "role"]
    form_edit_rules = ["name", "email", "telegram_id", "telegram_nickname", "role", "is_active"]
    


class DeviceAdmin(ModelView, model=Device):
    column_list = [Device.id, Device.name, Device.is_online, Device.last_seen, Device.created_at]
    column_searchable_list = [Device.name]
    column_sortable_list = [Device.id, Device.last_seen, Device.is_online]
    name = "Устройство"
    name_plural = "Устройства"
    icon = "fa-solid fa-camera"
    can_create = False
    can_edit = False
    can_delete = True

class EventAdmin(ModelView, model=Event):
    column_list = [Event.id, Event.type, Event.device_id, Event.is_confirmed, Event.confirmed_by, Event.created_at]
    column_searchable_list = [Event.type]
    column_sortable_list = [Event.id, Event.created_at, Event.is_confirmed]
    name = "Событие"
    name_plural = "События"
    icon = "fa-solid fa-bell"
    can_create = False
    can_edit = False
    can_delete = True

class MediaAdmin(ModelView, model=Media):
    column_list = [Media.id, Media.event_id, Media.type, Media.url, Media.created_at]
    column_sortable_list = [Media.id, Media.created_at]
    name = "Медиафайл"
    name_plural = "Медиафайлы"
    icon = "fa-solid fa-photo-film"
    can_create = False
    can_edit = False
    can_delete = True

class MonitoringSessionAdmin(ModelView, model=MonitoringSession):
    column_list = [MonitoringSession.id, MonitoringSession.is_active, MonitoringSession.activated_by, MonitoringSession.activated_at, MonitoringSession.deactivated_by, MonitoringSession.deactivated_at]
    column_sortable_list = [MonitoringSession.id, MonitoringSession.activated_at]
    name = "Сессия мониторинга"
    name_plural = "Сессии мониторинга"
    icon = "fa-solid fa-shield"
    can_create = False
    can_edit = False
    can_delete = False