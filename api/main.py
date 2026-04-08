from fastapi import FastAPI
from contextlib import asynccontextmanager
from features.auth.router import router as auth_router
from features.devices.router import router as device_router
from features.monitoring.router import router as monitoring_router
from features.events.router import router as events_router
from features.media.router import router as media_router
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from starlette.middleware.sessions import SessionMiddleware
from core.middleware import LoggingMiddleware
from arq import create_pool
from arq.connections import RedisSettings
from config import settings
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from core.limiter import limiter
from sqladmin import Admin
from database import engine
from admin import UserAdmin, DeviceAdmin, EventAdmin, MediaAdmin, MonitoringSessionAdmin, authentication_backend

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    yield
    await app.state.redis.close()

app = FastAPI(title="Home Security API", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(LoggingMiddleware)

admin = Admin(app, engine, authentication_backend=authentication_backend)
admin.add_view(UserAdmin)
admin.add_view(DeviceAdmin)
admin.add_view(EventAdmin)
admin.add_view(MediaAdmin)
admin.add_view(MonitoringSessionAdmin)

app.include_router(auth_router)
app.include_router(device_router)
app.include_router(monitoring_router)
app.include_router(events_router)
app.include_router(media_router)

