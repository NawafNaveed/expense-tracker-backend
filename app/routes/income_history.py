from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.auth import get_current_user
from app.schemas.income_history import IncomeHistoryCreate
from app.services.income_history import (add_income_history, get_income_history)

router = APIRouter(prefix="/income-history", tags=["Income History"])

@router.post("/")
def create_income_history(data: IncomeHistoryCreate, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return add_income_history(db, email, data)

@router.get("/")
def history(email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_income_history(db, email)