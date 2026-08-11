from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import get_current_user
from app.database import get_db
from app.services.dashboard import get_dashboard

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
@router.get("/{month}/{year}")
async def dashboard(month: int, year: int, email: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_dashboard(db, email, month, year)