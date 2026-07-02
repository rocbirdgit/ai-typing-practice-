from fastapi import APIRouter, Depends, HTTPException, Query, Header, Response
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from services.score_service import (
    create_score,
    get_user_scores,
    get_user_scores_count,
    get_today_rankings,
    get_week_rankings,
    get_user_mistakes,
    get_competition_rankings
)
from services.auth_service import create_guest_user, get_user_by_id
from schemas.score import ScoreCreate, ScoreResponse, ScoreListResponse
from typing import Optional

router = APIRouter(prefix="/typing", tags=["typing"])

async def get_current_user_id(
    x_user_id: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db)
) -> int:
    """
    获取当前用户 ID
    优先从请求头获取，验证用户存在则使用；不存在则创建新游客用户
    """
    if x_user_id:
        try:
            user_id = int(x_user_id)
            user = await get_user_by_id(db, user_id)
            if user:
                return user_id
        except (ValueError, TypeError):
            pass
    
    guest_user = await create_guest_user(db)
    return guest_user.id


@router.post("/submit", response_model=ScoreResponse)
async def submit_score(
    response: Response,
    score_create: ScoreCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    try:
        score = await create_score(db, score_create, user_id)
    except Exception as e:
        import traceback
        print(f"[ERROR] 成绩提交失败: {e}")
        traceback.print_exc()
        raise
    response.headers["x-user-id"] = str(user_id)
    return score

@router.get("/scores/user/{user_id}", response_model=ScoreListResponse)
async def get_user_score_list(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    scores = await get_user_scores(db, user_id, page, page_size)
    total = await get_user_scores_count(db, user_id)
    
    return {
        "items": scores,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.get("/rankings/today")
async def get_today_ranking(
    lang: str = Query("cn"),
    db: AsyncSession = Depends(get_db)
):
    rankings = await get_today_rankings(db, lang)
    return rankings

@router.get("/rankings/week")
async def get_week_ranking(
    lang: str = Query("cn"),
    db: AsyncSession = Depends(get_db)
):
    rankings = await get_week_rankings(db, lang)
    return rankings

@router.get("/rankings/competition")
async def get_competition_ranking(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db)
):
    """
    获取竞赛排行榜（前十名）
    
    :param limit: 返回数量，默认10
    :param db: 数据库会话
    :return: 竞赛排行榜列表
    """
    rankings = await get_competition_rankings(db, limit)
    return rankings

@router.get("/mistakes")
async def get_my_mistakes(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    mistakes = await get_user_mistakes(db, user_id)
    return mistakes
