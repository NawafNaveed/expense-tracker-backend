from datetime import datetime
from sqlalchemy import extract, or_, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.expense import Expense
from app.models.user import User
from app.models.finance import MonthlyFinance
from app.services.finance import calculate_monthly_savings

async def add_expense(db: AsyncSession, email: str, expense_data):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    expense_month = expense_data.date.month
    expense_year = expense_data.date.year
    result = await db.execute(select(MonthlyFinance).where(
        MonthlyFinance.user_id == user.id, 
        MonthlyFinance.month == expense_month,
        MonthlyFinance.year == expense_year
        )
    )
    finance = result.scalar_one_or_none()
    if not finance:
        return {
            "success": False,
            "message": (
                "Please complete your monthly finance "
                "information before adding expenses."
            )
        }

    result = await db.execute(select(Expense).where(
        Expense.user_id == user.id,
        extract("month", Expense.date) == expense_month,
        extract("year", Expense.date) == expense_year
        )
    )
    existing_expenses = result.scalars().all()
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
    await db.commit()
    await db.refresh(expense)
    await calculate_monthly_savings(db, finance)
    return {
        "success": True,
        "message": "Expense added successfully",
        "expense": expense
    }


async def update_expense(db: AsyncSession, email: str, expense_id: int, expense_data):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(select(Expense).where(Expense.id == expense_id, Expense.user_id == user.id))
    expense = result.scalar_one_or_none()
    if not expense:
        return {
            "success": False,
            "message": "Expense not found"
        }
    expense_month = expense_data.date.month
    expense_year = expense_data.date.year
    result = await db.execute(select(MonthlyFinance).where(
            MonthlyFinance.user_id == user.id,
            MonthlyFinance.month == expense_month,
            MonthlyFinance.year == expense_year
        )
    )
    finance = result.scalar_one_or_none()
    if not finance:
        return {
            "success": False,
            "message": "Monthly finance information not found."
        }
    result = await db.execute(select(Expense).where(
            Expense.user_id == user.id,
            extract("month", Expense.date) == expense_month,
            extract("year", Expense.date) == expense_year,
            Expense.id != expense_id
        )
    )
    other_expenses = result.scalars().all()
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
    await db.commit()
    await db.refresh(expense)
    await calculate_monthly_savings(db, finance)
    return {
        "success": True,
        "message": "Expense updated successfully",
        "expense": expense
    }

async def delete_expense(db: AsyncSession, email: str, expense_id: int):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(select(Expense).where(Expense.id == expense_id, Expense.user_id == user.id))
    expense = result.scalar_one_or_none()
    if not expense:
        return {
            "success": False,
            "message": "Expense not found"
        }
    expense_month = expense.date.month
    expense_year = expense.date.year
    result = await db.execute(select(MonthlyFinance).where(
        MonthlyFinance.user_id == user.id,
        MonthlyFinance.month == expense_month,
        MonthlyFinance.year == expense_year
        )
    )
    finance = result.scalar_one_or_none()
    await db.delete(expense)
    await db.commit()
    if finance:
        await calculate_monthly_savings(db, finance)
    return {
        "success": True,
        "message": "Expense deleted successfully"
    }

async def get_all_expenses(db: AsyncSession, email: str):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(select(Expense).where(Expense.user_id == user.id).order_by(Expense.date.desc()))
    expenses = result.scalars().all()
    return {
        "success": True,
        "expenses": expenses
    }


async def get_by_month(db: AsyncSession, email: str, month: int, year: int, search: str = None, category: str = None, page: int = 1, limit: int = 10):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    query = select(Expense).where(
        Expense.user_id == user.id,
        extract("month", Expense.date) == month,
        extract("year", Expense.date) == year
    )
    if category and category != "All": query = query.where(Expense.category == category)
    if search and search.strip():
        keyword = f"%{search.strip()}%"
        query = query.where(or_(Expense.category.ilike(keyword), Expense.description.ilike(keyword)))
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total_expenses = count_result.scalar_one()
    offset = (page - 1) * limit
    query = (query.order_by(Expense.date.desc()).offset(offset).limit(limit))
    result = await db.execute(query)
    expenses = result.scalars().all()
    return {
        "success": True,
        "expenses": expenses,
        "total": total_expenses
    }


async def get_current_month_expenses(db: AsyncSession, email: str, search: str = None, category: str = None, page: int = 1, limit: int = 10):
    today = datetime.today()
    return await get_by_month(db, email, today.month, today.year, search, category, page, limit)

async def get_total_expense(db: AsyncSession,  email: str, month: int, year: int):
    result = await db.execute(
        select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    result = await db.execute(select(Expense).where(
        Expense.user_id == user.id,
        extract("month", Expense.date) == month,
        extract("year", Expense.date) == year
        )
    )
    expenses = result.scalars().all()
    total = sum(expense.amount for expense in expenses)
    return {
        "success": True,
        "totalExpense": total
    }

async def category_wise_expense(db: AsyncSession, email: str, month: int, year: int):
    result = await get_by_month(db, email, month, year)
    if not result["success"]:
        return result
    data = {}
    for expense in result["expenses"]:
        data[expense.category] = data.get(expense.category, 0) + expense.amount
    return {
        "success": True,
        "categories": data
    }