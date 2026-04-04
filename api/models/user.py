from sqlalchemy import Column, Integer, String, Boolean, DateTime, BigInteger
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=True, unique=True)
    telegram_id = Column(BigInteger, nullable=True, unique=True)
    is_active = Column(Boolean, default=True)
    role = Column(String, default="member")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    hashed_password = Column(String, nullable=True)
    telegram_nickname = Column(String, nullable=True, unique=True)
