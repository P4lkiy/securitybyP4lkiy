from pydantic_settings import BaseSettings
from pydantic import model_validator

class Settings(BaseSettings):
    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    redis_url: str = "redis://localhost:6379"
    telegram_bot_token: str
    owner_secret_code: str
    


    async_database_url: str = ""
    model_config = {"env_file":".env"}

    @model_validator(mode="after")
    def set_async_url(self):
        self.async_database_url = self.database_url.replace(
            "postgresql://", "postgresql+asyncpg://"
        )
        return self

settings = Settings()