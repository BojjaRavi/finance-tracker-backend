from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import Income
from schemas.income_schema import IncomeCreate, IncomeUpdate, IncomeResponse, MonthlyIncomeResponse
from auth.oauth import get_current_user
from utils.validators import validate_amount
from typing import List, Optional
from sqlalchemy import func, extract

router = APIRouter(prefix="/api/income", tags=["Income"])

@router.post("/", response_model=IncomeResponse)
def create_income(
    income_data: IncomeCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new income entry"""
    try:
        validate_amount(income_data.amount)

        new_income = Income(
            user_id=current_user["user_id"],
            source=income_data.source,
            amount=income_data.amount,
            income_type=income_data.income_type
        )

        db.add(new_income)
        db.commit()
        db.refresh(new_income)

        return new_income
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create income entry"
        )

@router.get("/", response_model=List[IncomeResponse])
def get_user_income(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """Get user's income entries"""
    try:
        incomes = db.query(Income).filter(
            Income.user_id == current_user["user_id"]
        ).order_by(Income.date.desc()).offset(skip).limit(limit).all()

        return incomes
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve income entries"
        )

@router.get("/monthly", response_model=List[MonthlyIncomeResponse])
def get_monthly_income(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    year: Optional[int] = None
):
    """Get monthly income summary"""
    try:
        query = db.query(
            func.date_trunc('month', Income.date).label('month'),
            func.sum(Income.amount).label('total_income'),
            func.count(Income.id).label('income_count')
        ).filter(Income.user_id == current_user["user_id"])

        if year:
            query = query.filter(extract('year', Income.date) == year)

        query = query.group_by(func.date_trunc('month', Income.date)).order_by(
            func.date_trunc('month', Income.date).desc()
        )

        results = query.all()

        return [
            MonthlyIncomeResponse(
                month=result.month.strftime("%Y-%m"),
                total_income=result.total_income,
                income_count=result.income_count
            ) for result in results
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve monthly income"
        )

@router.put("/{income_id}", response_model=IncomeResponse)
def update_income(
    income_id: int,
    update_data: IncomeUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an income entry"""
    try:
        income = db.query(Income).filter(
            Income.id == income_id,
            Income.user_id == current_user["user_id"]
        ).first()

        if not income:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Income entry not found"
            )

        # Validate amount if provided
        if update_data.amount is not None:
            validate_amount(update_data.amount)

        # Update fields
        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(income, key, value)

        db.commit()
        db.refresh(income)

        return income
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update income entry"
        )

@router.delete("/{income_id}")
def delete_income(
    income_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an income entry"""
    try:
        income = db.query(Income).filter(
            Income.id == income_id,
            Income.user_id == current_user["user_id"]
        ).first()

        if not income:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Income entry not found"
            )

        db.delete(income)
        db.commit()

        return {"message": "Income entry deleted successfully"}
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete income entry"
        )