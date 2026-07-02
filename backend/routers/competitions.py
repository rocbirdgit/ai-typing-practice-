from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from services.competition_service import (
    create_competition,
    get_competition_by_id,
    get_competition_by_room_code,
    get_competitions,
    add_player,
    update_competition_status
)
from services.auth_service import create_guest_user
from schemas.competition import CompetitionCreate, CompetitionResponse
from models.competition import CompetitionStatus

router = APIRouter(prefix="/competitions", tags=["competitions"])

@router.post("/", response_model=CompetitionResponse)
async def create_competition_endpoint(
    article_id: int,
    duration: int = 5,
    ai_supervisor: bool = False,
    db: AsyncSession = Depends(get_db)
):
    import uuid
    room_code = f"ROOM_{uuid.uuid4().hex[:6].upper()}"
    
    guest_user = await create_guest_user(db)
    
    competition_create = CompetitionCreate(
        room_code=room_code,
        article_id=article_id,
        duration=duration,
        ai_supervisor=ai_supervisor
    )
    
    competition = await create_competition(db, competition_create, guest_user.id)
    return competition

@router.get("/")
async def list_competitions(
    status: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    competitions = await get_competitions(db, status, page, page_size)
    return competitions

@router.get("/{competition_id}", response_model=CompetitionResponse)
async def get_competition(
    competition_id: int,
    db: AsyncSession = Depends(get_db)
):
    competition = await get_competition_by_id(db, competition_id)
    if not competition:
        raise HTTPException(status_code=404, detail="Competition not found")
    return competition

@router.post("/{competition_id}/join")
async def join_competition(
    competition_id: int,
    db: AsyncSession = Depends(get_db)
):
    competition = await get_competition_by_id(db, competition_id)
    if not competition:
        raise HTTPException(status_code=404, detail="Competition not found")
    
    if competition.status != CompetitionStatus.waiting:
        raise HTTPException(status_code=400, detail="Competition has already started")
    
    guest_user = await create_guest_user(db)
    player = await add_player(db, competition_id, guest_user.id)
    return player

@router.post("/{competition_id}/start")
async def start_competition(
    competition_id: int,
    db: AsyncSession = Depends(get_db)
):
    competition = await get_competition_by_id(db, competition_id)
    if not competition:
        raise HTTPException(status_code=404, detail="Competition not found")
    
    updated = await update_competition_status(db, competition_id, CompetitionStatus.running)
    return updated
