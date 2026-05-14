from pydantic import BaseModel
from typing import List
from datetime import datetime

class AIAdvice(BaseModel):
    advice: str
    category: str
    priority: str  # high, medium, low
    actionable: bool

class AdviceResponse(BaseModel):
    advice_list: List[AIAdvice]
    generated_at: datetime

class AdviceLogResponse(BaseModel):
    id: int
    advice: str
    created_at: datetime

    class Config:
        from_attributes = True