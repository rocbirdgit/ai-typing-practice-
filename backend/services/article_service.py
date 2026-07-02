from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from models.article import Article, ArticleLanguage, ArticleDifficulty, ArticlePracticeType
from schemas.article import ArticleCreate
from typing import Optional, List

async def create_article(db: AsyncSession, article_create: ArticleCreate, author_id: int) -> Article:
    char_count = len(article_create.content)
    word_count = len(article_create.content.replace(" ", "").replace("\n", ""))
    
    db_article = Article(
        title=article_create.title,
        content=article_create.content,
        lang=ArticleLanguage[article_create.lang],
        category_id=article_create.category_id,
        author_id=author_id,
        is_public=article_create.is_public,
        char_count=char_count,
        word_count=word_count
    )
    
    db.add(db_article)
    await db.commit()
    await db.refresh(db_article)
    return db_article

async def get_article_by_id(db: AsyncSession, article_id: int) -> Optional[Article]:
    result = await db.execute(select(Article).where(Article.id == article_id))
    return result.scalar_one_or_none()

async def get_articles(db: AsyncSession, lang: Optional[str] = None, 
                      difficulty: Optional[str] = None, page: int = 1, 
                      page_size: int = 20) -> List[Article]:
    query = select(Article).where(Article.is_public == True)
    
    if lang:
        query = query.where(Article.lang == lang)
    if difficulty:
        query = query.where(Article.difficulty == difficulty)
    
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    return result.scalars().all()

async def get_articles_count(db: AsyncSession, lang: Optional[str] = None, 
                            difficulty: Optional[str] = None) -> int:
    query = select(func.count(Article.id)).where(Article.is_public == True)
    
    if lang:
        query = query.where(Article.lang == lang)
    if difficulty:
        query = query.where(Article.difficulty == difficulty)
    
    result = await db.execute(query)
    return result.scalar_one()

async def update_article_difficulty(db: AsyncSession, article_id: int, difficulty: str):
    article = await get_article_by_id(db, article_id)
    if article:
        article.difficulty = ArticleDifficulty[difficulty]
        await db.commit()
        await db.refresh(article)
    return article