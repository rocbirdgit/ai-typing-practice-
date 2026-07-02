from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Enum, Float, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base
from enum import Enum as PyEnum

class CompetitionStatus(PyEnum):
    waiting = "waiting"
    running = "running"
    finished = "finished"

class Competition(Base):
    __tablename__ = "competitions"
    
    id = Column(Integer, primary_key=True, index=True)
    room_code = Column(String(20), unique=True, nullable=False)
    creator_id = Column(Integer, ForeignKey("users.id"))
    article_id = Column(Integer, ForeignKey("articles.id"))
    duration = Column(Integer, nullable=False)
    status = Column(Enum(CompetitionStatus), default=CompetitionStatus.waiting)
    ai_supervisor = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    
    creator = relationship("User")
    article = relationship("Article")
    players = relationship("CompetitionPlayer", back_populates="competition")

class CompetitionPlayer(Base):
    __tablename__ = "competition_players"
    
    id = Column(Integer, primary_key=True, index=True)
    competition_id = Column(Integer, ForeignKey("competitions.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    wpm = Column(Integer, nullable=True)
    accuracy = Column(Float, nullable=True)
    rank = Column(Integer, nullable=True)
    behavior_log = Column(JSON, nullable=True)
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    
    competition = relationship("Competition", back_populates="players")
    user = relationship("User")