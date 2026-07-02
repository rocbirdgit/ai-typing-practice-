from sqlalchemy import Column, Integer, DateTime, ForeignKey, Float, JSON, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base
from enum import Enum as PyEnum

class TestType(PyEnum):
    en = "en"
    cn = "cn"
    group = "group"
    competition = "competition"

class Score(Base):
    __tablename__ = "scores"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=True)
    test_type = Column(Enum(TestType), nullable=False)
    duration = Column(Integer, nullable=False)
    wpm = Column(Integer, nullable=False)
    accuracy = Column(Float, nullable=False)
    error_chars = Column(JSON, nullable=True)
    typed_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="scores")
    article = relationship("Article")