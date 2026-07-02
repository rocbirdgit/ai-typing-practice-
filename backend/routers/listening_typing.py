"""
听声打字模块路由
提供素材管理、音频生成和自定义文本上传功能
"""
import os
import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from datetime import datetime
from typing import Optional

from schemas.listening_typing import (
    ListeningMaterial,
    MaterialListResponse,
    CreateMaterialRequest,
    CreateMaterialResponse
)
from services.tts_service import (
    generate_audio,
    get_audio_path,
    get_audio_url,
    calculate_duration
)

router = APIRouter(prefix="/listening-typing", tags=["listening-typing"])

# 素材文件路径
MATERIALS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "materials.json")


def load_materials() -> dict:
    """加载素材列表"""
    if not os.path.exists(MATERIALS_FILE):
        return {"materials": []}
    with open(MATERIALS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_materials(data: dict):
    """保存素材列表"""
    with open(MATERIALS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_next_id(materials: list) -> int:
    """获取下一个素材ID"""
    if not materials:
        return 1
    return max(m["id"] for m in materials) + 1


@router.get("/materials", response_model=MaterialListResponse)
async def get_materials(speed: str = "normal"):
    """
    获取素材列表
    
    :param speed: 语速(normal/fast/very-fast)，用于生成音频URL
    """
    data = load_materials()
    materials = []
    
    for item in data["materials"]:
        # 计算或估算时长
        duration = calculate_duration(item["text"], speed)
        
        # 生成音频URL
        audio_url = get_audio_url(item["id"], speed)
        
        materials.append(ListeningMaterial(
            id=item["id"],
            title=item["title"],
            text=item["text"],
            difficulty=item["difficulty"],
            duration=duration,
            audio_url=audio_url,
            created_at=item.get("created_at")
        ))
    
    return {"materials": materials}


@router.get("/materials/{material_id}")
async def get_material(material_id: int, speed: str = "normal"):
    """
    获取单个素材详情
    
    :param material_id: 素材ID
    :param speed: 语速
    """
    data = load_materials()
    for item in data["materials"]:
        if item["id"] == material_id:
            duration = calculate_duration(item["text"], speed)
            audio_url = get_audio_url(item["id"], speed)
            
            return ListeningMaterial(
                id=item["id"],
                title=item["title"],
                text=item["text"],
                difficulty=item["difficulty"],
                duration=duration,
                audio_url=audio_url,
                created_at=item.get("created_at")
            )
    
    raise HTTPException(status_code=404, detail="素材不存在")


@router.get("/audio/{material_id}/{speed}")
async def get_audio(material_id: int, speed: str):
    """
    获取音频文件
    
    :param material_id: 素材ID
    :param speed: 语速
    """
    # 验证语速参数
    if speed not in ["normal", "fast", "very-fast"]:
        raise HTTPException(status_code=400, detail="无效的语速参数")
    
    # 获取素材文本
    data = load_materials()
    text = None
    for item in data["materials"]:
        if item["id"] == material_id:
            text = item["text"]
            break
    
    if not text:
        raise HTTPException(status_code=404, detail="素材不存在")
    
    # 生成音频文件
    try:
        audio_path = await generate_audio(text, speed)
        
        if not os.path.exists(audio_path):
            raise HTTPException(status_code=500, detail="音频生成失败")
        
        return FileResponse(audio_path, media_type="audio/mpeg")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"音频生成错误: {str(e)}")


@router.post("/materials", response_model=CreateMaterialResponse)
async def create_material(request: CreateMaterialRequest):
    """
    创建自定义素材
    
    :param request: 创建请求，包含标题、文本和难度
    """
    # 验证文本长度
    if len(request.text.strip()) < 10:
        raise HTTPException(status_code=400, detail="文本内容至少需要10个字符")
    
    if len(request.text.strip()) > 2000:
        raise HTTPException(status_code=400, detail="文本内容不能超过2000个字符")
    
    # 验证标题长度
    if len(request.title.strip()) == 0:
        raise HTTPException(status_code=400, detail="标题不能为空")
    
    if len(request.title.strip()) > 50:
        raise HTTPException(status_code=400, detail="标题不能超过50个字符")
    
    # 验证难度
    if request.difficulty < 1 or request.difficulty > 3:
        raise HTTPException(status_code=400, detail="难度必须为1-3之间的整数")
    
    # 加载现有素材
    data = load_materials()
    
    # 创建新素材
    new_id = get_next_id(data["materials"])
    new_material = {
        "id": new_id,
        "title": request.title.strip(),
        "text": request.text.strip(),
        "difficulty": request.difficulty,
        "created_at": datetime.now().isoformat()
    }
    
    # 添加到列表并保存
    data["materials"].append(new_material)
    save_materials(data)
    
    # 计算时长和音频URL（使用默认语速）
    duration = calculate_duration(request.text, "normal")
    audio_url = get_audio_url(new_id, "normal")
    
    return CreateMaterialResponse(
        id=new_id,
        title=request.title.strip(),
        text=request.text.strip(),
        difficulty=request.difficulty,
        duration=duration,
        audio_url=audio_url
    )


@router.delete("/materials/{material_id}")
async def delete_material(material_id: int):
    """
    删除素材
    
    :param material_id: 素材ID
    """
    data = load_materials()
    
    # 查找并删除
    original_length = len(data["materials"])
    data["materials"] = [m for m in data["materials"] if m["id"] != material_id]
    
    if len(data["materials"]) == original_length:
        raise HTTPException(status_code=404, detail="素材不存在")
    
    # 保存
    save_materials(data)
    
    return {"success": True, "message": "素材删除成功"}
