from datetime import datetime
from sqlalchemy import extract, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.income_history import IncomeHistory
from app.models.user import User
from app.models.finance import MonthlyFinance
from app.models.expense import Expense

async def calculate_income_for_month(db: AsyncSession, user_id: int, base_income: int, month: int, year: int):
    result = await db.execute(select(IncomeHistory).where(IncomeHistory.user_id == user_id))
    history = result.scalars().all()
    income = base_income
    for change in history:
        if change.change_type != "bonus":
            continue
        if (change.effective_month == month and change.effective_year == year):
            income += change.amount
    return income

async def calculate_monthly_savings(db: AsyncSession, finance: MonthlyFinance):
    result = await db.execute(select(Expense).where(
        Expense.user_id == finance.user_id,
        extract("month", Expense.date) == finance.month,
        extract("year", Expense.date) == finance.year
        )
    )
    expenses = result.scalars().all()
    total_expense = sum(expense.amount for expense in expenses)
    finance.savings = finance.income - total_expense
    await db.commit()
    await db.refresh(finance)
    return finance.savings

async def save_finance(db: AsyncSession, email: str, finance_data):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(select(MonthlyFinance).where(
        MonthlyFinance.user_id == user.id,
        MonthlyFinance.month == finance_data.month,
        MonthlyFinance.year == finance_data.year
        )
    )
    finance = result.scalar_one_or_none()
    current = datetime.now()
    locked = (finance_data.year < current.year or ( finance_data.year == current.year and finance_data.month < current.month))
    if finance:
        if finance.locked:
            return {
                "success": False,
                "message": "Previous month cannot be edited"
            }
        finance.budget = finance_data.budget
        finance.savings_goal = finance.income - finance.budget
        finance.locked = locked
    else:
        result = await db.execute(select(MonthlyFinance).where(MonthlyFinance.user_id == user.id, (
            (MonthlyFinance.year < finance_data.year) | ((MonthlyFinance.year == finance_data.year) & 
            (MonthlyFinance.month < finance_data.month)))
            ).order_by(MonthlyFinance.year.desc(), MonthlyFinance.month.desc()).limit(1)
        )
        previous_finance = result.scalar_one_or_none()
        if previous_finance:
            base_income = previous_finance.base_income
            result = await db.execute(select(IncomeHistory).where(IncomeHistory.user_id == user.id))
            history = result.scalars().all()
            for change in history:
                after_previous = (change.effective_year > previous_finance.year or (
                    change.effective_year == previous_finance.year and change.effective_month > previous_finance.month)
                )
                on_or_before_new = (change.effective_year < finance_data.year or (
                    change.effective_year == finance_data.year and change.effective_month <= finance_data.month)
                )
                if not (after_previous and on_or_before_new):
                    continue
                if change.change_type == "increment":
                    base_income += change.amount
                elif change.change_type == "decrement":
                    base_income -= change.amount
        else:
            base_income = finance_data.base_income
        income = await calculate_income_for_month(db, user.id, base_income, finance_data.month, finance_data.year)
        savings_goal = income - finance_data.budget
        finance = MonthlyFinance(
            user_id=user.id,
            month=finance_data.month,
            year=finance_data.year,
            base_income=base_income,
            income=income,
            budget=finance_data.budget,
            savings_goal=savings_goal,
            savings=income,
            locked=locked
        )
        db.add(finance)
    await db.commit()
    await db.refresh(finance)
    await calculate_monthly_savings(db, finance)
    return {
        "success": True,
        "message": "Finance saved successfully",
        "finance": finance
    }

async def get_by_month(db: AsyncSession, email: str, month: int, year: int):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(select(MonthlyFinance).where(
        MonthlyFinance.user_id == user.id,
        MonthlyFinance.month == month,
        MonthlyFinance.year == year
        )
    )
    finance = result.scalar_one_or_none()
    if not finance:
        return {
            "success": False,
            "message": "Finance not found"
        }
    return {
        "success": True,
        "finance": finance
    }

async def get_previous_finance(db: AsyncSession, email: str, month: int, year: int):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(
        select(MonthlyFinance).where(MonthlyFinance.user_id == user.id, (
            (MonthlyFinance.year < year) | 
            ((MonthlyFinance.year == year) & (MonthlyFinance.month < month)))
        ).order_by(MonthlyFinance.year.desc(), MonthlyFinance.month.desc()).limit(1)
    )
    finance = result.scalar_one_or_none()
    if not finance:
        return {
            "success": False,
            "message": "No previous finance found"
        }
    return {
        "success": True,
        "finance": finance
    }

async def get_summary(db: AsyncSession, email: str, month: int, year: int):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(select(MonthlyFinance).where(
        MonthlyFinance.user_id == user.id,
        MonthlyFinance.month == month,
        MonthlyFinance.year == year
        )
    )
    finance = result.scalar_one_or_none()
    if not finance:
        return {
            "success": False,
            "message": "Finance not found"
        }
    result = await db.execute(select(Expense).where(
        Expense.user_id == user.id, 
        extract("month", Expense.date) == month,
        extract("year", Expense.date) == year
        )
    )
    expenses = result.scalars().all()
    total_expense = sum(expense.amount for expense in expenses)
    balance = finance.income - total_expense
    remaining_budget = finance.budget - total_expense
    summary = {
        "base_income": finance.base_income,
        "income": finance.income,
        "budget": finance.budget,
        "savings_goal": finance.savings_goal,
        "total_expense": total_expense,
        "remaining_budget": remaining_budget,
        "balance": balance,
        "savings": finance.savings
    }
    return {
        "success": True,
        "summary": summary
    }