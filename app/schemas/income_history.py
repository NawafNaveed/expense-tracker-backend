from pydantic import BaseModel, Field

class IncomeHistoryCreate(BaseModel):

    change_type: str = Field(pattern="^(increment|decrement|bonus)$")
    amount: int = Field(gt=0)
    effective_month: int = Field(ge=1, le=12)
    effective_year: int = Field(ge=2000)
    description: str | None = None

class IncomeHistoryResponse(BaseModel):
    id: int
    change_type: str
    amount: int
    effective_month: int
    effective_year: int
    description: str | None
    created_at: object

    class Config:
        from_attributes = True
