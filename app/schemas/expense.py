from datetime import date
from pydantic import BaseModel, Field

class ExpenseCreate(BaseModel):
    category: str = Field(
        min_length=2,
        max_length=50
    )
    amount: int = Field(
        gt=0
    )
    date: date
    description: str | None = Field(
        default=None,
        max_length=255
    )

class ExpenseUpdate(BaseModel):
    category: str = Field(
        min_length=2,
        max_length=50
    )
    amount: int = Field(
        gt=0
    )
    date: date
    description: str | None = Field(
        default=None,
        max_length=255
    )

class ExpenseResponse(BaseModel):
    id: int
    category: str
    amount: int
    date: date
    description: str | None
    class Config:
        from_attributes = True