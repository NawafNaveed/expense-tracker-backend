from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.schemas.expense import ExpenseCreate, ExpenseUpdate

from app.services.expense import (
    add_expense,
    update_expense,
    delete_expense,
    get_all_expenses,
    get_by_month,
    get_current_month_expenses,
    get_total_expense,
    category_wise_expense
)

router = APIRouter(prefix="/expense", tags=["Expense"])

@router.post("/")
def create_expense(expense: ExpenseCreate, email: str = Depends(get_current_user),db: Session = Depends(get_db)):
    return add_expense(db, email, expense)

@router.put("/{expense_id}")
def edit_expense( expense_id: int, expense: ExpenseUpdate, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return update_expense(db, email, expense_id, expense)

@router.delete("/{expense_id}")
def remove_expense(expense_id: int, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return delete_expense(db, email, expense_id)

@router.get("/")
def all_expenses(email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_all_expenses(db, email)
@router.get("/current")
def current_month(search: str = None, category: str = None, page: int = 1, limit: int = 10, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_current_month_expenses(db, email, search, category, page, limit)

@router.get("/total/{month}/{year}")
def total(month: int, year: int, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_total_expense(db, email, month, year)

@router.get("/chart/{month}/{year}")
def chart(month: int, year: int, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return category_wise_expense(db, email, month, year)

@router.get("/{month}/{year}")
def expenses_by_month(month: int, year: int, email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_by_month(db, email, month, year)