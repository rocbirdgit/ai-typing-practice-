from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from models.score import Score, TestType
from models.mistake_focus import MistakeFocus
from schemas.score import ScoreCreate
from typing import Optional, List
from datetime import datetime, timedelta

async def create_score(db: AsyncSession, score_create: ScoreCreate, user_id: int) -> Score:
    # 安全获取 TestType，无效值默认为 cn
    try:
        test_type = TestType[score_create.test_type]
    except KeyError:
        test_type = TestType.cn

    db_score = Score(
        user_id=user_id,
        article_id=score_create.article_id,
        test_type=test_type,
        duration=score_create.duration,
        wpm=score_create.wpm,
        accuracy=score_create.accuracy,
        error_chars=score_create.error_chars,
        typed_text=score_create.typed_text
    )

    db.add(db_score)
    await db.commit()
    await db.refresh(db_score)

    await update_mistake_focus(db, user_id, score_create.error_chars or [])

    return db_score

async def update_mistake_focus(db: AsyncSession, user_id: int, error_chars: List):
    for error in error_chars:
        if not isinstance(error, dict):
            continue
        char = error.get("char", "")
        if not char:
            continue

        try:
            count = int(error.get("count", 1))
        except (TypeError, ValueError):
            count = 1

        result = await db.execute(
            select(MistakeFocus).where(MistakeFocus.user_id == user_id, MistakeFocus.wrong_word == char)
        )
        existing = result.scalar_one_or_none()

        if existing:
            existing.count += count
            existing.last_occurred = datetime.now()
        else:
            new_mistake = MistakeFocus(
                user_id=user_id,
                wrong_word=char,
                count=count
            )
            db.add(new_mistake)

    await db.commit()

async def get_user_scores(db: AsyncSession, user_id: int, page: int = 1, page_size: int = 20) -> List[Score]:
    query = select(Score).where(Score.user_id == user_id).order_by(desc(Score.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    return result.scalars().all()

async def get_user_scores_count(db: AsyncSession, user_id: int) -> int:
    query = select(func.count(Score.id)).where(Score.user_id == user_id)
    result = await db.execute(query)
    return result.scalar_one()

async def get_today_rankings(db: AsyncSession, lang: str = "cn", limit: int = 50) -> List[Score]:
    """获取今日排行榜，使用日期范围查询保证 SQLite/MySQL 兼容性"""
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    query = select(Score).where(
        Score.test_type == lang,
        Score.created_at >= today_start
    ).order_by(desc(Score.wpm), desc(Score.accuracy)).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

async def get_week_rankings(db: AsyncSession, lang: str = "cn", limit: int = 50) -> List[Score]:
    """获取本周排行榜，使用日期范围查询保证 SQLite/MySQL 兼容性"""
    one_week_ago = datetime.now() - timedelta(days=7)
    query = select(Score).where(
        Score.test_type == lang,
        Score.created_at >= one_week_ago
    ).order_by(desc(Score.wpm), desc(Score.accuracy)).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

async def get_user_mistakes(db: AsyncSession, user_id: int, limit: int = 20) -> List[MistakeFocus]:
    query = select(MistakeFocus).where(MistakeFocus.user_id == user_id)\
        .order_by(desc(MistakeFocus.count), desc(MistakeFocus.last_occurred))\
        .limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

async def get_score_by_id(db: AsyncSession, score_id: int) -> Optional[Score]:
    result = await db.execute(select(Score).where(Score.id == score_id))
    return result.scalar_one_or_none()


async def get_competition_rankings(db: AsyncSession, limit: int = 10) -> List[dict]:
    """
    获取竞赛排行榜（前十名）
    
    :param db: 数据库会话
    :param limit: 返回记录数，默认10
    :return: 排行榜列表，包含用户信息
    """
    from models.user import User
    
    query = select(
        Score.id,
        Score.wpm,
        Score.accuracy,
        Score.created_at,
        User.nickname,
        User.avatar_url
    ).join(
        User, Score.user_id == User.id
    ).where(
        Score.test_type == TestType.competition
    ).order_by(
        desc(Score.wpm),
        desc(Score.accuracy)
    ).limit(limit)
    
    result = await db.execute(query)
    rows = result.all()
    
    rankings = []
    for row in rows:
        rankings.append({
            "id": row.id,
            "wpm": row.wpm,
            "accuracy": round(row.accuracy, 1),
            "created_at": row.created_at.isoformat() if row.created_at else None,
            "user": {
                "nickname": row.nickname,
                "avatar_url": row.avatar_url
            }
        })
    
    return rankings


async def submit_competition_score(
    db: AsyncSession, 
    user_id: int, 
    article_id: int,
    wpm: int, 
    accuracy: float, 
    duration: int,
    error_chars: list = None,
    typed_text: str = None
) -> Score:
    """
    提交竞赛成绩，并检查是否进入排行榜前十
    
    :param db: 数据库会话
    :param user_id: 用户ID
    :param article_id: 文章ID
    :param wpm: 打字速度
    :param accuracy: 准确率
    :param duration: 用时（秒）
    :param error_chars: 错误字符列表
    :param typed_text: 输入的文本
    :return: 成绩记录
    """
    score = Score(
        user_id=user_id,
        article_id=article_id,
        test_type=TestType.competition,
        duration=duration,
        wpm=wpm,
        accuracy=accuracy,
        error_chars=error_chars,
        typed_text=typed_text
    )
    
    db.add(score)
    await db.commit()
    await db.refresh(score)
    
    return score