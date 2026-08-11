from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies.auth import get_current_user
from app.schemas.finance import FinanceCreate
from app.services.finance import (
    save_finance,
    get_by_month,
    get_previous_finance,
    get_summary
)


router = APIRouter(prefix="/finance", tags=["Finance"])
@router.put("/")
async def save(finance: FinanceCreate, email: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await save_finance(db, email, finance)

@router.get("/{month}/{year}")
async def get_finance(month: int, year: int, email: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_by_month(db, email, month, year)

@router.get("/previous/{month}/{year}")
async def previous_finance(month: int, year: int, email: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_previous_finance(db, email,  month, year)

@router.get("/summary/{month}/{year}")
async def summary(month: int, year: int, email: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_summary(db, email, month, year)