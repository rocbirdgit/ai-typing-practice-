from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict

class CompetitionBase(BaseModel):
    room_code: str
    article_id: int
    duration: int = 5
    ai_supervisor: bool = False

class CompetitionCreate(CompetitionBase):
    pass

class CompetitionResponse(CompetitionBase):
    id: int
    creator_id: int
    status: str
    created_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class CompetitionPlayerBase(BaseModel):
    user_id: int
    wpm: Optional[int] = None
    accuracy: Optional[float] = None
    rank: Optional[int] = None
    behavior_log: Optional[List[Dict]] = None

class CompetitionPlayerResponse(CompetitionPlayerBase):
    id: int
    competition_id: int
    joined_at: datetime
    
    class Config:
        from_attributes = True