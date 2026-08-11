from app.schemas.user import UserUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User


async def get_user_profile(db: AsyncSession, email: str):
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

async def update_profile(db: AsyncSession, email: str, user_data: UserUpdate):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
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
    await db.commit()
    await db.refresh(user)
    return {
        "success": True,
        "message": "Profile updated successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }