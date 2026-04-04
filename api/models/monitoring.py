from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from database import Base

class MonitoringSession(Base):
    __tablename__ = "monitoring_sessions"

    id = Column(Integer, primary_key=True, index=True)
    is_active = Column(Boolean, default=True)
    activated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    activated_at = Column(DateTime(timezone=True), server_default=func.now())
    deactivated_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    deactivated_at = Column(DateTime(timezone=True), nullable=True) 