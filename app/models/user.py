from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    finance = relationship("MonthlyFinance", back_populates="user",cascade="all, delete-orphan")
    expenses = relationship("Expense",back_populates="user",cascade="all, delete-orphan")
    income_history = relationship("IncomeHistory", back_populates="user", cascade="all, delete-orphan")