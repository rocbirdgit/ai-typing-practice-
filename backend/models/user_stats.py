from sqlalchemy import Column, Integer, DateTime, ForeignKey, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base

class UserStats(Base):
    __tablename__ = "user_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    total_typing_time = Column(Integer, default=0)
    total_chars = Column(Integer, default=0)
    total_words = Column(Integer, default=0)
    avg_wpm = Column(Float, default=0)
    avg_accuracy = Column(Float, default=0)
    best_wpm = Column(Integer, default=0)
    best_accuracy = Column(Float, default=0)
    tests_completed = Column(Integer, default=0)
    competitions_won = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    user = relationship("User", back_populates="stats")