from sqlalchemy import Column, Integer, String, DateTime, Enum, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base
from enum import Enum as PyEnum

class UserRole(PyEnum):
    guest = "guest"
    registered = "registered"
    vip = "vip"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    wx_openid = Column(String(50), unique=True, nullable=True)
    nickname = Column(String(50), nullable=False, default="User")
    avatar_url = Column(String(255), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.guest)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    settings = Column(JSON, nullable=True, default={})
    
    articles = relationship("Article", back_populates="author")
    scores = relationship("Score", back_populates="user")
    mistakes = relationship("MistakeFocus", back_populates="user")
    favorites = relationship("ArticleFavorite", back_populates="user")
    stats = relationship("UserStats", back_populates="user", uselist=False)
    daily_challenges = relationship("DailyChallenge", back_populates="user")