from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from database.models import NeedOrWant, PaymentMethod

class ExpenseBase(BaseModel):
    title: str
    category: str
    amount: float
    description: Optional[str] = None
    need_or_want: NeedOrWant
    payment_method: PaymentMethod

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    amount: Optional[float] = None
    description: Optional[str] = None
    need_or_want: Optional[NeedOrWant] = None
    payment_method: Optional[PaymentMethod] = None

class ExpenseResponse(ExpenseBase):
    id: int
    user_id: int
    date: datetime

    class Config:
        from_attributes = True