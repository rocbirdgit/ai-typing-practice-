import os
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from core.config import settings


def _ensure_db_dir():
    """确保数据库文件所在目录存在"""
    db_path = Path(settings.SQLITE_DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)


_ensure_db_dir()

# SQLite 异步引擎
DATABASE_URL = f"sqlite+aiosqlite:///{settings.SQLITE_DB_PATH}"

async_engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    # SQLite 并发设置
    connect_args={"check_same_thread": False}
)


@event.listens_for(async_engine.sync_engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    """SQLite 连接初始化：启用外键约束 + WAL 模式（提升并发写入性能）"""
    import sqlite3
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()


AsyncSessionLocal = sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()


async def get_db():
    """获取数据库会话的依赖函数"""
    async with AsyncSessionLocal() as session:
        yield session
