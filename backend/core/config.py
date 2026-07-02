from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from pathlib import Path

class Settings(BaseSettings):
    # 数据库配置 - SQLite（开源项目零配置部署）
    # 数据库文件路径，默认位于项目根目录的 data/kukutype.db
    SQLITE_DB_PATH: str = str(Path(__file__).parent.parent.parent / "data" / "kukutype.db")

    # Redis 配置（可选，用于缓存和会话管理）
    REDIS_URL: str = "redis://localhost:6379/0"

    # DeepSeek AI 配置
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/v1/chat/completions"

    # 阿里云 TTS 配置
    ALIBABA_TTS_ACCESS_KEY: Optional[str] = None
    ALIBABA_TTS_SECRET_KEY: Optional[str] = None

    # 微信登录配置
    WECHAT_APP_ID: Optional[str] = None
    WECHAT_APP_SECRET: Optional[str] = None

    model_config = SettingsConfigDict(env_file=".env", extra='ignore')

settings = Settings()
