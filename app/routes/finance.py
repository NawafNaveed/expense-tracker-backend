from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.auth import get_current_user

from app.schemas.finance import FinanceCreate
from app.services.finance import (save_finance,
    get_by_month,
    get_previous_finance,
    get_summary
)
router = APIRouter(prefix="/finance", tags=["Finance"])

@router.put("/")
def save(finance: FinanceCreate, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return save_finance(db, email, finance)

@router.get("/{month}/{year}")
def get_finance(month: int, year: int, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_by_month(db, email, month, year)

@router.get("/previous/{month}/{year}")
def previous_finance(month: int, year: int, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_previous_finance(db, email, month, year)

@router.get("/summary/{month}/{year}")
def summary(month: int, year: int, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_summary(db, email, month, year)
