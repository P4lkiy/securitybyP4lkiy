from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime

class UserCreateTelegram(BaseModel):
    name: str
    telegram_id: int
    telegram_nickname: str

class UserCreateAdmin(BaseModel):
    email: EmailStr
    name: str
    password: str
    secret_code: str
    

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr | None = None
    telegram_nickname: str | None = None
    name: str
    role: str
    is_active: bool
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: int | None = None
    
class TelegramLogin(BaseModel):
    telegram_id: int

class UserInvite(BaseModel):
    telegram_id: int
    role: str = "member"  # member или owner

    
class BroadcastSchema(BaseModel):
    text: str