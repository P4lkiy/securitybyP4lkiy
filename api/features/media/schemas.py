from pydantic import BaseModel, ConfigDict
from datetime import datetime



class MediaCreate(BaseModel):
    event_id: int
    url: str
    type: str

class MediaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    url: str
    created_at: datetime

