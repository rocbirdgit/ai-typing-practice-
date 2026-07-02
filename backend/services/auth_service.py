from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models.user import User, UserRole
from schemas.user import UserCreate, UserResponse
from typing import Optional

async def create_user(db: AsyncSession, user_create: UserCreate) -> User:
    db_user = User(
        username=user_create.username,
        nickname=user_create.nickname,
        avatar_url=user_create.avatar_url,
        role=UserRole[user_create.role] if user_create.role else UserRole.guest
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()

async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()

async def create_guest_user(db: AsyncSession) -> User:
    import uuid
    guest_username = f"guest_{uuid.uuid4().hex[:8]}"
    guest_nickname = f"游客{guest_username[-4:]}"
    
    db_user = User(
        username=guest_username,
        nickname=guest_nickname,
        role=UserRole.guest
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user
