from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)
from sqlalchemy.orm import declarative_base
from app.config import DATABASE_URL

async_database_url = (
    DATABASE_URL
    .replace("postgresql://", "postgresql+asyncpg://", 1)
    .split("?")[0]
)

engine = create_async_engine(async_database_url, connect_args={"ssl": True})
SessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()
async def get_db():
    async with SessionLocal() as db:
        yield db