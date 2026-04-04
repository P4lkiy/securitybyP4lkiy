from pydantic import BaseModel, ConfigDict
from datetime import datetime

class EventCreate(BaseModel):
    type: str

class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: str
    created_at: datetime
    is_confirmed: bool 
    confirmed_by: int | None = None
    confirmed_at: datetime | None = None


class EventConfirm(BaseModel):
    message: str
