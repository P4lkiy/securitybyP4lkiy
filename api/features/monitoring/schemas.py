from pydantic import BaseModel, ConfigDict
from datetime import datetime

class MonitoringResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    is_active: bool
    activated_by: int
    activated_at: datetime
    deactivated_by: int | None = None
    deactivated_at: datetime | None = None

class MonitoringStatus(BaseModel):
    is_active: bool