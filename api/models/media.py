from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from database import Base

class Media(Base):
    __tablename__="media"
    
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    type = Column(String, nullable=False, )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    url = Column(String, nullable=False, unique=True)
