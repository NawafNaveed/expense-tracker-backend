from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.security import hash_password, verify_password
from app.utils.jwt import create_access_token, create_refresh_token
def signup( db: Session, user_data):
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        return {
            "success": False,
            "message": "Email already exists"
        }

    user = User(
        name=user_data.name,
        email=user_data.email,
        password=hash_password(user_data.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "success": True,
        "message": "Account created"
    }

def login(db: Session, user_data):
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user:
        return {
            "success": False,
            "message": "Invalid email or password"
        }
    if not verify_password(user_data.password,user.password):
        return {
            "success": False,
            "message": "Invalid email or password"
        }

    access_token = create_access_token({"sub": user.email})
    refresh_token = create_refresh_token({"sub": user.email})
    return {
        "success": True,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }