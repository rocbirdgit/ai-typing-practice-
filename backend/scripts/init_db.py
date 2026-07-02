"""
数据库初始化脚本

功能:
1. 创建 SQLite 数据库文件和所有表结构
2. 导入种子测试数据
3. 提供重置数据库的选项

使用方法:
    python scripts/init_db.py              # 初始化数据库（如果已存在则跳过）
    python scripts/init_db.py --reset      # 删除并重建数据库
    python scripts/init_db.py --seed-only  # 仅导入种子数据（表结构已存在）
"""
import asyncio
import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

# 添加项目内依赖目录（aiosqlite 等本地安装的依赖）
_libs_dir = Path(__file__).parent.parent / ".libs"
if _libs_dir.exists() and str(_libs_dir) not in sys.path:
    sys.path.insert(0, str(_libs_dir))

from sqlalchemy.ext.asyncio import create_async_engine
from core.database import Base, _ensure_db_dir
from core.config import settings
# 导入所有模型以确保它们被注册到 Base.metadata
from models import user, article, score, friend, competition, mistake_focus, user_stats, daily_challenge  # noqa


async def create_tables():
    """创建所有表结构"""
    _ensure_db_dir()
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{settings.SQLITE_DB_PATH}",
        connect_args={"check_same_thread": False}
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    print(f"[OK] 表结构创建成功: {settings.SQLITE_DB_PATH}")


async def seed_data():
    """导入种子数据"""
    import aiosqlite
    seed_file = Path(__file__).parent.parent / "seed_data.sql"

    if not seed_file.exists():
        print(f"[WARN] 种子数据文件不存在: {seed_file}")
        return

    async with aiosqlite.connect(settings.SQLITE_DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON")
        sql_content = seed_file.read_text(encoding="utf-8")

        # 移除 SQL 注释行（-- 开头的行）
        lines = []
        for line in sql_content.split("\n"):
            stripped = line.strip()
            if stripped.startswith("--"):
                continue
            lines.append(line)
        sql_clean = "\n".join(lines)

        # 按分号分割并执行每条 SQL
        statements = [s.strip() for s in sql_clean.split(";") if s.strip()]
        count = 0
        for stmt in statements:
            try:
                await db.execute(stmt)
                count += 1
            except Exception as e:
                print(f"[WARN] SQL 执行失败: {e}")
                print(f"  SQL: {stmt[:100]}...")
        await db.commit()
        print(f"[OK] 种子数据导入成功，执行了 {count} 条 SQL 语句")


async def reset_database():
    """重置数据库：删除文件并重建"""
    db_path = Path(settings.SQLITE_DB_PATH)
    if db_path.exists():
        db_path.unlink()
        print(f"[OK] 已删除旧数据库: {db_path}")
    # 同时删除 WAL 和 SHM 文件
    for suffix in ["-wal", "-shm"]:
        extra = Path(str(db_path) + suffix)
        if extra.exists():
            extra.unlink()


async def main():
    """主函数：解析命令行参数并执行"""
    args = sys.argv[1:]
    reset = "--reset" in args
    seed_only = "--seed-only" in args

    if reset:
        await reset_database()

    if not seed_only:
        await create_tables()

    await seed_data()
    print("\n[完成] 数据库初始化成功！")
    print(f"  数据库位置: {settings.SQLITE_DB_PATH}")
    print(f"  启动后端: uvicorn main:app --reload")


if __name__ == "__main__":
    asyncio.run(main())
