from pydantic import BaseModel, ConfigDict
from datetime import datetime

class DeviceCreate(BaseModel):
    name: str

class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    token: str
    is_online: bool
    last_seen: datetime
    created_at: datetime


class DevicePing(BaseModel):
    status: str
    token: str