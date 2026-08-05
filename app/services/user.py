from app.schemas.user import UserUpdate 
from sqlalchemy.orm import Session
from app.models.user import User

def get_user_profile(db: Session, email: str):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    return {
        "success": True,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }

def update_profile(db: Session, email: str, user_data: UserUpdate):
    user = db.query(User).filter( User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    name = user_data.name.strip()
    if not name:
        return {
            "success": False,
            "message": "Name cannot be empty"
        }
    user.name = name
    db.commit()
    db.refresh(user)
    return {
        "success": True,
        "message": "Profile updated successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }