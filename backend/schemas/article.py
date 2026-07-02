from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class ArticleBase(BaseModel):
    title: str
    content: str
    lang: str = "cn"
    category_id: Optional[int] = None
    is_public: bool = True

class ArticleCreate(ArticleBase):
    pass

class ArticleResponse(ArticleBase):
    id: int
    author_id: Optional[int] = None
    difficulty: Optional[str] = None
    char_count: int
    word_count: int
    ai_generated: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True

class ArticleListResponse(BaseModel):
    items: List[ArticleResponse]
    total: int
    page: int
    page_size: int