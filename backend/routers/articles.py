from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from services.article_service import (
    create_article,
    get_article_by_id,
    get_articles,
    get_articles_count
)
from services.auth_service import create_guest_user
from schemas.article import ArticleCreate, ArticleResponse, ArticleListResponse

router = APIRouter(prefix="/articles", tags=["articles"])

@router.get("/", response_model=ArticleListResponse)
async def list_articles(
    lang: str = Query(None),
    difficulty: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    articles = await get_articles(db, lang, difficulty, page, page_size)
    total = await get_articles_count(db, lang, difficulty)
    
    return {
        "items": articles,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.post("/", response_model=ArticleResponse)
async def create_article_endpoint(
    article_create: ArticleCreate,
    db: AsyncSession = Depends(get_db)
):
    guest_user = await create_guest_user(db)
    article = await create_article(db, article_create, guest_user.id)
    return article

@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(
    article_id: int,
    db: AsyncSession = Depends(get_db)
):
    article = await get_article_by_id(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article
