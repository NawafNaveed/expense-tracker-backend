from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.auth import get_current_user
from app.schemas.user import UserUpdate
from app.services.user import (get_user_profile, update_profile)

router = APIRouter(prefix="/profile", tags=["Profile"])

@router.get("/")
def profile(email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_user_profile(db, email)

@router.put("/")
def update_user_profile(user: UserUpdate, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return update_profile(db, email, user)