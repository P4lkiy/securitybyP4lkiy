from fastapi import FastAPI
from contextlib import asynccontextmanager
from features.auth.router import router as auth_router
from features.devices.router import router as device_router
from features.monitoring.router import router as monitoring_router
from features.events.router import router as events_router
from features.media.router import router as media_router
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from core.middleware import LoggingMiddleware
from arq import create_pool
from arq.connections import RedisSettings
from config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    yield
    await app.state.redis.close()

app = FastAPI(title="Home Security API", lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(LoggingMiddleware)

app.include_router(auth_router)
app.include_router(device_router)
app.include_router(monitoring_router)
app.include_router(events_router)
app.include_router(media_router)

