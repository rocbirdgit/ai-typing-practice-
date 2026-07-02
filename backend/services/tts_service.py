"""
TTS服务模块
使用edge-tts将文本转换为语音文件
支持三种语速：正常、较快、极快
音频文件缓存到本地，避免重复生成
"""
import os
import asyncio
import hashlib
import edge_tts

# 音频缓存目录
AUDIO_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

# 语速映射
RATE_MAP = {
    "normal": "+0%",
    "fast": "+50%",
    "very-fast": "+100%"
}

# 默认语音
DEFAULT_VOICE = "zh-CN-XiaoxiaoNeural"


def get_audio_filename(text: str, speed: str) -> str:
    """
    根据文本和语速生成唯一文件名
    使用MD5哈希确保相同内容生成相同文件名
    """
    content = f"{text}_{speed}"
    hash_str = hashlib.md5(content.encode()).hexdigest()
    return f"{hash_str}_{speed}.mp3"


def get_audio_path(text: str, speed: str) -> str:
    """获取音频文件完整路径"""
    filename = get_audio_filename(text, speed)
    return os.path.join(AUDIO_DIR, filename)


async def generate_audio(text: str, speed: str = "normal") -> str:
    """
    生成音频文件并返回文件路径
    
    :param text: 要转换的文本
    :param speed: 语速(normal/fast/very-fast)
    :return: 音频文件路径
    """
    audio_path = get_audio_path(text, speed)
    
    # 如果文件已存在，直接返回
    if os.path.exists(audio_path):
        return audio_path
    
    # 获取语速参数
    rate = RATE_MAP.get(speed, "+0%")
    
    # 创建TTS通信对象
    communicate = edge_tts.Communicate(text, DEFAULT_VOICE, rate=rate)
    
    # 生成音频文件
    await communicate.save(audio_path)
    
    return audio_path


def get_audio_url(material_id: int, speed: str) -> str:
    """
    获取音频URL路径（用于前端访问）
    
    :param material_id: 素材ID
    :param speed: 语速
    :return: 音频URL
    """
    return f"/api/listening-typing/audio/{material_id}/{speed}"


def calculate_duration(text: str, speed: str = "normal") -> float:
    """
    估算音频时长（秒）
    
    :param text: 文本内容
    :param speed: 语速
    :return: 估算时长（秒）
    """
    # 基础估算：中文字符平均0.3秒/字
    base_chars_per_second = 3.3
    
    # 根据语速调整
    multiplier = {
        "normal": 1.0,
        "fast": 1.5,
        "very-fast": 2.0
    }.get(speed, 1.0)
    
    # 计算中文字符数
    chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    total_chars = max(chinese_chars, len(text))
    
    return total_chars / (base_chars_per_second * multiplier)
