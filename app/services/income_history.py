from datetime import datetime
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.income_history import IncomeHistory
from app.models.finance import MonthlyFinance
from app.services.finance import (calculate_monthly_savings, calculate_income_for_month)

def is_same_or_after(month: int, year: int, effective_month: int, effective_year: int):
    return (year > effective_year or (year == effective_year and month >= effective_month))

def update_future_finance_income(db: Session, user_id: int, effective_month: int, effective_year: int, change_type: str, amount: int):
    finances = db.query(MonthlyFinance).filter(MonthlyFinance.user_id == user_id).all()
    for finance in finances:
        if not is_same_or_after(finance.month, finance.year, effective_month, effective_year):
            continue
        if change_type == "increment":
            finance.base_income += amount
        elif change_type == "decrement":
            finance.base_income -= amount
        finance.income = calculate_income_for_month(db, user_id, finance.base_income, finance.month, finance.year)
        finance.savings_goal = finance.income - finance.budget
        calculate_monthly_savings(db, finance)

def add_income_history(db: Session, email: str, history_data):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    current = datetime.now()
    if (history_data.effective_year < current.year or (
        history_data.effective_year == current.year and history_data.effective_month < current.month)):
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
    db.commit()
    db.refresh(income_history)
    update_future_finance_income(db, user.id, history_data.effective_month, history_data.effective_year, history_data.change_type, history_data.amount)
    db.commit()
    return {
        "success": True,
        "message": "Income change recorded successfully",
        "income_history": income_history
    }

def get_income_history(db: Session, email: str):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    income_history = db.query(IncomeHistory).filter(IncomeHistory.user_id == user.id).order_by(
        IncomeHistory.effective_year.desc(),
        IncomeHistory.effective_month.desc(),
        IncomeHistory.created_at.desc()
    ).all()
    return {
        "success": True,
        "income_history": income_history
    }