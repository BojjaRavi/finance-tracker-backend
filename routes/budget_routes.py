from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from database.database import get_db

from schemas.budget_schema import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
    BudgetWithSpent
)

from services.budget_service import BudgetService

from auth.oauth import get_current_user

from utils.validators import (
    validate_amount,
    validate_month_format
)

router = APIRouter(
    prefix="/api/budgets",
    tags=["Budgets"]
)


# CREATE BUDGET
@router.post("/", response_model=BudgetResponse)
def create_budget(
    budget_data: BudgetCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:

        validate_amount(budget_data.limit_amount)

        validate_month_format(budget_data.month)

        return BudgetService.create_budget(
            current_user["user_id"],
            budget_data,
            db
        )

    except HTTPException as e:
        raise e

    except Exception as e:

        print("Create budget error:", e)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create budget"
        )


# GET USER BUDGETS
@router.get("/", response_model=List[BudgetWithSpent])
def get_user_budgets(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    month: Optional[str] = None
):

    try:

        if month:
            validate_month_format(month)

        return BudgetService.get_user_budgets(
            current_user["user_id"],
            db,
            month
        )

    except HTTPException as e:
        raise e

    except Exception as e:

        print("Get budgets error:", e)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve budgets"
        )


# GET BUDGET ALERTS
@router.get("/alerts")
def get_budget_alerts(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:

        alerts = BudgetService.get_budget_alerts(
            current_user["user_id"],
            db
        )

        return {
            "alerts": alerts
        }

    except Exception as e:

        print("Budget alerts error:", e)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve budget alerts"
        )


# UPDATE BUDGET
@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    update_data: BudgetUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:

        if update_data.limit_amount is not None:
            validate_amount(update_data.limit_amount)

        if update_data.month is not None:
            validate_month_format(update_data.month)

        return BudgetService.update_budget(
            current_user["user_id"],
            budget_id,
            update_data,
            db
        )

    except HTTPException as e:
        raise e

    except Exception as e:

        print("Update budget error:", e)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update budget"
        )


# DELETE BUDGET
@router.delete("/{budget_id}")
def delete_budget(
    budget_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:

        return BudgetService.delete_budget(
            current_user["user_id"],
            budget_id,
            db
        )

    except HTTPException as e:
        raise e

    except Exception as e:

        print("Delete budget error:", e)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete budget"
        )