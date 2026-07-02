from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from typing import Optional, List, Dict, Any

class ScoreBase(BaseModel):
    model_config = ConfigDict(extra='ignore')

    article_id: Optional[int] = None
    test_type: str = "cn"
    duration: int = 1
    wpm: int
    accuracy: float
    # 错误字符列表，元素为 {char: str, count: int} 字典
    error_chars: Optional[List[Dict[str, Any]]] = None
    typed_text: Optional[str] = None

    @field_validator('article_id', mode='before')
    @classmethod
    def parse_article_id(cls, v):
        """解析 article_id，支持 None、空字符串、字符串数字"""
        if v is None:
            return None
        if isinstance(v, int):
            return v
        if isinstance(v, str):
            if v.strip() == '':
                return None
            try:
                return int(v)
            except ValueError:
                return None
        return None

    @field_validator('error_chars', mode='before')
    @classmethod
    def clean_error_chars(cls, v):
        """清理错误字符列表，过滤 None 和非字典元素，确保 char/count 字段合法"""
        if v is None:
            return None
        if not isinstance(v, list):
            return []
        cleaned = []
        for item in v:
            if not isinstance(item, dict):
                continue
            char = item.get('char')
            count = item.get('count', 1)
            if char is None or char == '':
                continue
            try:
                count = int(count)
            except (TypeError, ValueError):
                count = 1
            cleaned.append({'char': str(char), 'count': count})
        return cleaned

    @field_validator('accuracy', mode='before')
    @classmethod
    def parse_accuracy(cls, v):
        """解析 accuracy 字段，支持数字或字符串数字"""
        if v is None:
            return 0.0
        if isinstance(v, (int, float)):
            return float(v)
        if isinstance(v, str):
            try:
                return float(v.rstrip('%').strip())
            except (ValueError, AttributeError):
                return 0.0
        return 0.0

    @field_validator('test_type', mode='before')
    @classmethod
    def normalize_test_type(cls, v):
        """规范化 test_type，无效值默认为 cn"""
        valid = {'en', 'cn', 'group', 'competition'}
        if v is None or v not in valid:
            return 'cn'
        return v

class ScoreCreate(ScoreBase):
    pass

class ScoreResponse(ScoreBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ScoreListResponse(BaseModel):
    items: List[ScoreResponse]
    total: int
    page: int
    page_size: int