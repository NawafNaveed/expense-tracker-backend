from pydantic import BaseModel, Field
class FinanceCreate(BaseModel):
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2000)
    base_income: int = Field(gt=0)
    budget: int = Field(gt=0)


class FinanceResponse(BaseModel):
    id: int
    month: int
    year: int
    base_income: int
    income: int
    budget: int
    savings_goal: int
    savings: int
    locked: bool

    class Config:
        from_attributes = True
