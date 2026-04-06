from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    telegram_bot_token: str
    api_url: str = "http://localhost:8000"
    redis_url: str = "redis://localhost:6379"
    
    model_config = {"env_file":".env"}

settings = Settings()