from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime

class DashboardStats(BaseModel):
    total_income: float
    total_expenses: float
    total_budget: float
    savings: float
    expense_categories: Dict[str, float]
    monthly_trend: List[Dict[str, Any]]

class FinancialScore(BaseModel):
    score: int  # 0-100
    grade: str  # A, B, C, D, F
    factors: Dict[str, Any]
    recommendations: List[str]

class DashboardResponse(BaseModel):
    stats: DashboardStats
    recent_transactions: List[Dict[str, Any]]
    budget_status: List[Dict[str, Any]]
    financial_score: FinancialScore