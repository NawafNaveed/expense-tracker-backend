from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies.auth import get_current_user
from app.schemas.user import UserUpdate
from app.services.user import get_user_profile, update_profile

router = APIRouter(prefix="/profile", tags=["Profile"])

@router.get("/")
async def profile(email: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_user_profile(db, email)

@router.put("/")
async def update_user_profile(user: UserUpdate, email: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await update_profile(db, email, user)