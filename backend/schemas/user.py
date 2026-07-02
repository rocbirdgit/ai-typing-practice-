from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any

class UserBase(BaseModel):
    username: str
    nickname: str = "用户"
    avatar_url: Optional[str] = None

class UserCreate(UserBase):
    role: str = "guest"

class UserUpdate(BaseModel):
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None

class UserResponse(UserBase):
    id: int
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True
