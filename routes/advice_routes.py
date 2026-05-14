from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database.database import get_db
from schemas.advice_schema import AdviceResponse, AdviceLogResponse
from services.advice_service import AdviceService
from auth.oauth import get_current_user
from typing import List

router = APIRouter(prefix="/api/advice", tags=["AI Advice"])

@router.get("/", response_model=AdviceResponse)
def get_financial_advice(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get personalized AI-powered financial advice"""
    try:
        advice_list = AdviceService.generate_ai_advice(current_user["user_id"], db)

        from datetime import datetime
        return AdviceResponse(
            advice_list=advice_list,
            generated_at=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate financial advice"
        )

@router.get("/history", response_model=List[AdviceLogResponse])
def get_advice_history(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """Get user's advice history"""
    try:
        if limit < 1 or limit > 50:
            limit = 10

        history = AdviceService.get_advice_history(current_user["user_id"], db, limit)
        return history
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve advice history"
        )