from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.income_history import IncomeHistory
from app.models.finance import MonthlyFinance
from app.services.finance import (calculate_monthly_savings, calculate_income_for_month)

def is_same_or_after(month: int, year: int, effective_month: int, effective_year: int):
    return (year > effective_year or ( year == effective_year and month >= effective_month))

async def update_future_finance_income(db: AsyncSession, user_id: int, effective_month: int, effective_year: int, change_type: str, amount: int):
    result = await db.execute(select(MonthlyFinance).where(MonthlyFinance.user_id == user_id))
    finances = result.scalars().all()
    for finance in finances:
        if not is_same_or_after(finance.month, finance.year, effective_month, effective_year):
            continue
        if change_type == "increment":
            finance.base_income += amount
        elif change_type == "decrement":
            finance.base_income -= amount
        finance.income = await calculate_income_for_month(db, user_id, finance.base_income, finance.month, finance.year)
        finance.savings_goal = finance.income - finance.budget
        await calculate_monthly_savings(db, finance)

async def add_income_history(db: AsyncSession, email: str, history_data):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    current = datetime.now()
    if (history_data.effective_year < current.year or 
        ( history_data.effective_year == current.year and history_data.effective_month < current.month)):
        return {
            "success": False,
            "message": "Previous months cannot be changed"
        }
    income_history = IncomeHistory(
        user_id=user.id,
        change_type=history_data.change_type,
        amount=history_data.amount,
        effective_month=history_data.effective_month,
        effective_year=history_data.effective_year,
        description=history_data.description
    )
    db.add(income_history)
    await db.commit()
    await db.refresh(income_history)
    await update_future_finance_income(db, user.id, history_data.effective_month, history_data.effective_year, history_data.change_type, history_data.amount)
    await db.commit()
    return {
        "success": True,
        "message": "Income change recorded successfully",
        "income_history": income_history
    }


async def get_income_history(db: AsyncSession, email: str):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(select(IncomeHistory).where(IncomeHistory.user_id == user.id).order_by(
        IncomeHistory.effective_year.desc(),
        IncomeHistory.effective_month.desc(),
        IncomeHistory.created_at.desc()
        )
    )
    income_history = result.scalars().all()
    return {
        "success": True,
        "income_history": income_history
    }