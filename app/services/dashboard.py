from sqlalchemy.orm import Session
from sqlalchemy import extract
from app.models.user import User
from app.models.finance import MonthlyFinance
from app.models.expense import Expense

def get_previous_savings(db: Session, user_id: int, month: int, year: int):
    previous_finance = db.query(MonthlyFinance).filter(
        MonthlyFinance.user_id == user_id, ((MonthlyFinance.year < year) |
            ((MonthlyFinance.year == year) & (MonthlyFinance.month < month))
        )).order_by(MonthlyFinance.year.desc(), MonthlyFinance.month.desc()).first()
    if not previous_finance:
        return 0
    return previous_finance.savings

def get_dashboard(db: Session, email: str, month: int, year: int):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    finance = db.query(MonthlyFinance).filter(
        MonthlyFinance.user_id == user.id,
        MonthlyFinance.month == month,
        MonthlyFinance.year == year
    ).first()
    expenses = db.query(Expense).filter(
        Expense.user_id == user.id,
        extract("month", Expense.date) == month,
        extract("year", Expense.date) == year
    ).all()
    total_expense = sum(expense.amount for expense in expenses)
    user_data = {
        "name": user.name,
        "email": user.email
    }
    previous_finance = db.query(MonthlyFinance).filter(
        MonthlyFinance.user_id == user.id, ((MonthlyFinance.year < year) | 
        ((MonthlyFinance.year == year) & (MonthlyFinance.month < month)))
        ).order_by(MonthlyFinance.year.desc(), MonthlyFinance.month.desc()).first()
    previous_savings = (
        previous_finance.savings
        if previous_finance
        else 0
    )
    if not finance:
        previous_income = (
            previous_finance.income
            if previous_finance
            else 0
        )
        return {
            "success": True,
            "user": user_data,
            "dashboard": {
                "income": previous_income,
                "budget": 0,
                "savings_goal": 0,
                "total_expense": total_expense,
                "remaining_budget": 0,
                "balance": 0,
                "saving": 0,
                "previous_savings": previous_savings,
                "wallet": previous_savings
            },
            "message": "Finance not found"
        }
    balance = finance.income - total_expense
    remaining_budget = finance.budget - total_expense
    wallet = previous_savings + finance.income - total_expense
    return {
        "success": True,
        "user": user_data,
        "dashboard": {
            "income": finance.income,
            "budget": finance.budget,
            "savings_goal": finance.savings_goal,
            "total_expense": total_expense,
            "remaining_budget": remaining_budget,
            "balance": balance,
            "saving": finance.savings,
            "previous_savings": previous_savings,
            "wallet": wallet
        }
    }