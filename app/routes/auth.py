from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    Request
)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import JWTError, jwt
from app.config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
    SECRET_KEY,
    ALGORITHM
)

from app.database import get_db
from app.schemas.user import UserSignup, UserLogin
from app.services.auth import signup, login
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.utils.jwt import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])
@router.post("/signup")
async def signup_user(user: UserSignup,db: AsyncSession = Depends(get_db)):
    return await signup(db, user)

@router.post("/login")
async def login_user(user: UserLogin, response: Response, db: AsyncSession = Depends(get_db)):
    result = await login(db, user)
    if result["success"]:
        response.set_cookie(
            key="access_token",
            value=result["access_token"],
            httponly=True,
            secure=True,
            samesite="none",
            max_age=60 * ACCESS_TOKEN_EXPIRE_MINUTES,
            path="/"
        )
        response.set_cookie(
            key="refresh_token",
            value=result["refresh_token"],
            httponly=True,
            secure=True,
            samesite="none",
            max_age=60 * 60 * 24 * REFRESH_TOKEN_EXPIRE_DAYS,
            path="/"
        )
        result.pop("access_token", None)
        result.pop("refresh_token", None)
    return result

@router.get("/me")
async def get_me(email: str = Depends(get_current_user),db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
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

@router.post("/refresh")
async def refresh_token(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=401,detail="Refresh token not found")
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        if token_type != "refresh":
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        new_access_token = create_access_token({"sub": user.email})
        response.set_cookie(
            key="access_token",
            value=new_access_token,
            httponly=True,
            secure=True,
            samesite="none",
            max_age=60 * ACCESS_TOKEN_EXPIRE_MINUTES,
            path="/"
        )
        return {
            "success": True,
            "message": "Access token refreshed successfully"
        }
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token",path="/",secure=True,samesite="none")
    response.delete_cookie(key="refresh_token", path="/", secure=True, samesite="none")
    return {
        "success": True,
        "message": "Logged out successfully"
    }