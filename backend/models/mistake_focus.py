from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base

class MistakeFocus(Base):
    __tablename__ = "mistake_focus"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    wrong_word = Column(String(50), nullable=False)
    count = Column(Integer, default=1)
    last_occurred = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="mistakes")