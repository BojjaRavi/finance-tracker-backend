from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from database.models import IncomeType

class IncomeBase(BaseModel):
    source: str
    amount: float
    income_type: IncomeType

class IncomeCreate(IncomeBase):
    pass

class IncomeUpdate(BaseModel):
    source: Optional[str] = None
    amount: Optional[float] = None
    income_type: Optional[IncomeType] = None

class IncomeResponse(IncomeBase):
    id: int
    user_id: int
    date: datetime

    class Config:
        from_attributes = True

class MonthlyIncomeResponse(BaseModel):
    month: str
    total_income: float
    income_count: int