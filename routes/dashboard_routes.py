from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database.database import get_db
from schemas.dashboard_schema import DashboardResponse, FinancialScore
from services.analytics_service import AnalyticsService
from auth.oauth import get_current_user
from database.models import Income, Expense
from typing import List, Dict, Any

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/", response_model=DashboardResponse)
def get_dashboard_data(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive dashboard data"""
    try:
        # Get user stats
        stats = AnalyticsService.get_user_stats(current_user["user_id"], db)

        # Get financial score
        score_data = AnalyticsService.calculate_financial_score(current_user["user_id"], db)

        # Get recent transactions (last 5 income + last 5 expenses)
        recent_income = db.query(Income).filter(
            Income.user_id == current_user["user_id"]
        ).order_by(Income.date.desc()).limit(5).all()

        recent_expenses = db.query(Expense).filter(
            Expense.user_id == current_user["user_id"]
        ).order_by(Expense.date.desc()).limit(5).all()

        # Combine and sort recent transactions
        recent_transactions = []
        for income in recent_income:
            recent_transactions.append({
                "id": income.id,
                "type": "income",
                "title": income.source,
                "amount": income.amount,
                "date": income.date,
                "category": income.income_type.value
            })

        for expense in recent_expenses:
            recent_transactions.append({
                "id": expense.id,
                "type": "expense",
                "title": expense.title,
                "amount": expense.amount,
                "date": expense.date,
                "category": expense.category
            })

        # Sort by date (most recent first)
        recent_transactions.sort(key=lambda x: x["date"], reverse=True)
        recent_transactions = recent_transactions[:10]  # Keep only 10 most recent

        # Get budget status (simplified)
        budget_status = []
        # This would be more complex in a real implementation
        # For now, just return empty list

        financial_score = FinancialScore(
            score=score_data["score"],
            grade=score_data["grade"],
            factors=score_data["factors"],
            recommendations=score_data["recommendations"]
        )

        return DashboardResponse(
            stats=stats,
            recent_transactions=recent_transactions,
            budget_status=budget_status,
            financial_score=financial_score
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve dashboard data"
        )

@router.get("/score", response_model=FinancialScore)
def get_financial_score(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's financial health score"""
    try:
        score_data = AnalyticsService.calculate_financial_score(current_user["user_id"], db)

        return FinancialScore(
            score=score_data["score"],
            grade=score_data["grade"],
            factors=score_data["factors"],
            recommendations=score_data["recommendations"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate financial score"
        )