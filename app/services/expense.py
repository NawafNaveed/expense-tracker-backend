from datetime import datetime

from sqlalchemy import extract, or_
from sqlalchemy.orm import Session

from app.models.expense import Expense
from app.models.user import User
from app.models.finance import MonthlyFinance
from app.services.finance import calculate_monthly_savings


def add_expense(db: Session,email: str, expense_data):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    expense_month = expense_data.date.month
    expense_year = expense_data.date.year
    finance = db.query(MonthlyFinance).filter(
        MonthlyFinance.user_id == user.id,
        MonthlyFinance.month == expense_month,
        MonthlyFinance.year == expense_year
    ).first()
    if not finance:
        return {
            "success": False,
            "message": "Please complete your monthly finance information before adding expenses."
        }
    existing_expenses = db.query(Expense).filter(
        Expense.user_id == user.id,
        extract("month", Expense.date) == expense_month,
        extract("year", Expense.date) == expense_year
    ).all()
    current_total = sum(expense.amount for expense in existing_expenses)
    new_total = current_total + expense_data.amount
    if new_total > finance.income:
        return {
            "success": False,
            "message": "Total expenses cannot be greater than your income."
        }
    expense = Expense(
        user_id=user.id,
        category=expense_data.category,
        amount=expense_data.amount,
        date=expense_data.date,
        description=expense_data.description
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    calculate_monthly_savings(db, finance)
    return {
        "success": True,
        "message": "Expense added successfully",
        "expense": expense
    }

def update_expense(db: Session, email: str, expense_id: int, expense_data):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == user.id
    ).first()
    if not expense:
        return {
            "success": False,
            "message": "Expense not found"
        }
    expense_month = expense_data.date.month
    expense_year = expense_data.date.year
    finance = db.query(MonthlyFinance).filter(
        MonthlyFinance.user_id == user.id,
        MonthlyFinance.month == expense_month,
        MonthlyFinance.year == expense_year
    ).first()
    if not finance:
        return {
            "success": False,
            "message": "Monthly finance information not found."
        }
    other_expenses = db.query(Expense).filter(
        Expense.user_id == user.id,
        extract("month", Expense.date) == expense_month,
        extract("year", Expense.date) == expense_year,
        Expense.id != expense_id
    ).all()

    current_total = sum(item.amount for item in other_expenses)
    new_total = current_total + expense_data.amount
    if new_total > finance.income:
        return {
            "success": False,
            "message": "Total expenses cannot be greater than your income."
        }
    expense.category = expense_data.category
    expense.amount = expense_data.amount
    expense.date = expense_data.date
    expense.description = expense_data.description
    db.commit()
    db.refresh(expense)
    calculate_monthly_savings(db, finance)
    return {
        "success": True,
        "message": "Expense updated successfully",
        "expense": expense
    }


def delete_expense(db: Session, email: str, expense_id: int):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == user.id
    ).first()
    if not expense:
        return {
            "success": False,
            "message": "Expense not found"
        }
    expense_month = expense.date.month
    expense_year = expense.date.year
    finance = db.query(MonthlyFinance).filter(
        MonthlyFinance.user_id == user.id,
        MonthlyFinance.month == expense_month,
        MonthlyFinance.year == expense_year).first()
    db.delete(expense)
    db.commit()
    if finance:
        calculate_monthly_savings(db, finance)

    return {
        "success": True,
        "message": "Expense deleted successfully"
    }

def get_all_expenses(db: Session, email: str):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    expenses = db.query(Expense).filter(Expense.user_id == user.id).order_by(Expense.date.desc()).all()
    return {
        "success": True,
        "expenses": expenses
    }


def get_by_month(db: Session, email: str, month: int, year: int, search: str = None, category: str = None, page: int = 1, limit: int = 10):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    query = db.query(Expense).filter(
        Expense.user_id == user.id,
        extract("month", Expense.date) == month,
        extract("year", Expense.date) == year
    )
    if category and category != "All":
        query = query.filter(Expense.category == category)
    if search and search.strip():
        keyword = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Expense.category.ilike(keyword),
                Expense.description.ilike(keyword)
            )
        )
    total_expenses = query.count()
    offset = (page - 1) * limit
    expenses = (query.order_by(Expense.date.desc()).offset(offset).limit(limit).all())
    return {
        "success": True,
        "expenses": expenses,
        "total": total_expenses
    }

def get_current_month_expenses(db: Session, email: str, search: str = None, category: str = None, page: int = 1, limit: int = 10):
    today = datetime.today()
    return get_by_month(db, email, today.month, today.year, search, category, page, limit)

def get_total_expense(db: Session, email: str, month: int, year: int):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    expenses = db.query(Expense).filter(
        Expense.user_id == user.id,
        extract("month", Expense.date) == month,
        extract("year", Expense.date) == year
    ).all()

    total = sum(expense.amount for expense in expenses)
    return {
        "success": True,
        "totalExpense": total
    }

def category_wise_expense(db: Session, email: str, month: int, year: int):
    result = get_by_month(db, email, month, year)
    if not result["success"]:
        return result
    data = {}
    for expense in result["expenses"]:
        data[expense.category] = (data.get(expense.category, 0) + expense.amount)
    return {
        "success": True,
        "categories": data
    }
