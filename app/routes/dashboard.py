from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user
from app.database import get_db
from app.services.dashboard import get_dashboard

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
@router.get("/{month}/{year}")
def dashboard(month:int, year:int, email:str = Depends(get_current_user), db:Session = Depends(get_db)):
    return get_dashboard(db, email, month, year)
