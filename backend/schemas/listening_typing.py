"""
听声打字模块数据模型定义
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ListeningMaterial(BaseModel):
    """听声打字素材模型"""
    id: int
    title: str
    text: str
    difficulty: int
    duration: float
    audio_url: str
    created_at: Optional[str] = None


class MaterialListResponse(BaseModel):
    """素材列表响应"""
    materials: list[ListeningMaterial]


class CreateMaterialRequest(BaseModel):
    """创建素材请求"""
    title: str
    text: str
    difficulty: int = 1


class CreateMaterialResponse(BaseModel):
    """创建素材响应"""
    id: int
    title: str
    text: str
    difficulty: int
    duration: float
    audio_url: str


class AudioResponse(BaseModel):
    """音频响应"""
    success: bool
    message: str
    audio_url: Optional[str] = None
