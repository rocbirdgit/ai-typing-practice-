from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pinyin_utils import (
    text_to_exercise,
    build_syllable_map,
    get_valid_chars,
    is_valid_char_for_syllable,
    load_exercises
)

router = APIRouter()


class CustomTextRequest(BaseModel):
    """用户上传自定义文本的请求模型"""
    text: str


@router.get("/exercises")
async def get_exercises(stage: str):
    """
    获取指定阶段的练习题
    参数:
        stage: 练习阶段，可选值：basic_syllable, whole_syllable, common_word, confusing_word, sentence, article
    """
    exercises = load_exercises()
    if stage not in exercises:
        raise HTTPException(status_code=400, detail=f"无效的练习阶段: {stage}")
    return {
        "stage": stage,
        "exercises": exercises[stage]
    }


@router.post("/exercises/custom")
async def create_custom_exercise(request: CustomTextRequest):
    """
    接收用户上传的文本，转换为练习题格式
    """
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="文本不能为空")
    
    exercise = text_to_exercise(request.text)
    return exercise


@router.get("/valid_chars/{syllable}")
async def get_valid_chars_for_syllable(syllable: str):
    """
    获取某音节的所有合法同音字（用于基础阶段宽松判对）
    """
    build_syllable_map()
    valid_chars = get_valid_chars(syllable)
    return {
        "syllable": syllable,
        "valid_chars": valid_chars
    }


@router.get("/stages")
async def get_stages():
    """
    获取所有练习阶段信息
    """
    stages_info = [
        {
            "id": "basic_syllable",
            "name": "基础声韵母",
            "description": "练习基础音节，如 ba, pa, ma, chi, shi 等"
        },
        {
            "id": "whole_syllable",
            "name": "整体认读音节",
            "description": "练习整体认读音节，如 yi, wu, yu, yin, ying 等"
        },
        {
            "id": "common_word",
            "name": "常用双字词",
            "description": "练习常用双字词，需要精确匹配"
        },
        {
            "id": "confusing_word",
            "name": "易错音辨析",
            "description": "练习平翘舌/前后鼻音易错词"
        },
        {
            "id": "sentence",
            "name": "短句练习",
            "description": "练习短句输入"
        },
        {
            "id": "article",
            "name": "短文练习",
            "description": "练习短文输入"
        }
    ]
    return {"stages": stages_info}
