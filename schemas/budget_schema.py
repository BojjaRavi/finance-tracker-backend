from pydantic import BaseModel
from typing import Optional

class BudgetBase(BaseModel):
    category: str
    limit_amount: float
    month: str  # Format: YYYY-MM

class BudgetCreate(BudgetBase):
    pass

class BudgetUpdate(BaseModel):
    category: Optional[str] = None
    limit_amount: Optional[float] = None
    month: Optional[str] = None

class BudgetResponse(BudgetBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

class BudgetWithSpent(BudgetResponse):
    spent_amount: float
    remaining_amount: float
    percentage_used: float