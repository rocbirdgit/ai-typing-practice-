from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from models.competition import Competition, CompetitionPlayer, CompetitionStatus
from schemas.competition import CompetitionCreate
from typing import Optional, List
from datetime import datetime

async def create_competition(db: AsyncSession, competition_create: CompetitionCreate, creator_id: int) -> Competition:
    db_competition = Competition(
        room_code=competition_create.room_code,
        creator_id=creator_id,
        article_id=competition_create.article_id,
        duration=competition_create.duration,
        ai_supervisor=competition_create.ai_supervisor
    )
    
    db.add(db_competition)
    await db.commit()
    await db.refresh(db_competition)
    
    await add_player(db, db_competition.id, creator_id)
    
    return db_competition

async def add_player(db: AsyncSession, competition_id: int, user_id: int) -> CompetitionPlayer:
    db_player = CompetitionPlayer(
        competition_id=competition_id,
        user_id=user_id
    )
    
    db.add(db_player)
    await db.commit()
    await db.refresh(db_player)
    return db_player

async def get_competition_by_id(db: AsyncSession, competition_id: int) -> Optional[Competition]:
    result = await db.execute(select(Competition).where(Competition.id == competition_id))
    return result.scalar_one_or_none()

async def get_competition_by_room_code(db: AsyncSession, room_code: str) -> Optional[Competition]:
    result = await db.execute(select(Competition).where(Competition.room_code == room_code))
    return result.scalar_one_or_none()

async def get_competitions(db: AsyncSession, status: Optional[str] = None, page: int = 1, page_size: int = 20) -> List[Competition]:
    query = select(Competition)
    
    if status:
        query = query.where(Competition.status == status)
    
    query = query.order_by(desc(Competition.created_at)).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    return result.scalars().all()

async def update_competition_status(db: AsyncSession, competition_id: int, status: CompetitionStatus):
    competition = await get_competition_by_id(db, competition_id)
    if competition:
        competition.status = status
        if status == CompetitionStatus.running:
            competition.started_at = datetime.now()
        elif status == CompetitionStatus.finished:
            competition.finished_at = datetime.now()
        await db.commit()
        await db.refresh(competition)
    return competition

async def update_player_score(db: AsyncSession, player_id: int, wpm: int, accuracy: float):
    result = await db.execute(select(CompetitionPlayer).where(CompetitionPlayer.id == player_id))
    player = result.scalar_one_or_none()
    if player:
        player.wpm = wpm
        player.accuracy = accuracy
        await db.commit()
        await db.refresh(player)
    return player

async def finalize_competition(db: AsyncSession, competition_id: int):
    competition = await get_competition_by_id(db, competition_id)
    if not competition:
        return None
    
    query = select(CompetitionPlayer).where(CompetitionPlayer.competition_id == competition_id)\
        .order_by(desc(CompetitionPlayer.wpm), desc(CompetitionPlayer.accuracy))
    result = await db.execute(query)
    players = result.scalars().all()
    
    for i, player in enumerate(players, 1):
        player.rank = i
        await db.commit()
    
    competition.status = CompetitionStatus.finished
    competition.finished_at = datetime.now()
    await db.commit()
    await db.refresh(competition)
    
    return competition