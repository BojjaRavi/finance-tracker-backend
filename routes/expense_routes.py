from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import Expense
from schemas.expense_schema import ExpenseCreate, ExpenseUpdate, ExpenseResponse
from auth.oauth import get_current_user
from utils.validators import validate_amount, validate_category, validate_need_or_want, validate_payment_method_enum
from typing import List, Optional
from sqlalchemy import func, extract

router = APIRouter(prefix="/api/expenses", tags=["Expenses"])

@router.post("/", response_model=ExpenseResponse)
def create_expense(
    expense_data: ExpenseCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new expense entry"""
    try:
        validate_amount(expense_data.amount)
        validate_category(expense_data.category)
        validate_need_or_want(expense_data.need_or_want)
        validate_payment_method_enum(expense_data.payment_method)

        new_expense = Expense(
            user_id=current_user["user_id"],
            title=expense_data.title,
            category=expense_data.category,
            amount=expense_data.amount,
            description=expense_data.description,
            need_or_want=expense_data.need_or_want,
            payment_method=expense_data.payment_method
        )

        db.add(new_expense)
        db.commit()
        db.refresh(new_expense)

        return new_expense
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create expense entry"
        )

@router.get("/", response_model=List[ExpenseResponse])
def get_user_expenses(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = None,
    month: Optional[str] = None
):
    """Get user's expense entries with optional filtering"""
    try:
        query = db.query(Expense).filter(Expense.user_id == current_user["user_id"])

        if category:
            validate_category(category)
            query = query.filter(Expense.category == category)

        if month:
            try:
                year, month_num = map(int, month.split('-'))
                query = query.filter(
                    extract('year', Expense.date) == year,
                    extract('month', Expense.date) == month_num
                )
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid month format. Use YYYY-MM"
                )

        expenses = query.order_by(Expense.date.desc()).offset(skip).limit(limit).all()

        return expenses
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve expense entries"
        )

@router.get("/categories")
def get_expense_categories():
    """Get available expense categories"""
    from utils.constants import EXPENSE_CATEGORIES
    return {"categories": EXPENSE_CATEGORIES}

@router.get("/summary")
def get_expense_summary(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    month: Optional[str] = None
):
    """Get expense summary by category"""
    try:
        query = db.query(
            Expense.category,
            func.sum(Expense.amount).label('total'),
            func.count(Expense.id).label('count')
        ).filter(Expense.user_id == current_user["user_id"])

        if month:
            try:
                year, month_num = map(int, month.split('-'))
                query = query.filter(
                    extract('year', Expense.date) == year,
                    extract('month', Expense.date) == month_num
                )
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid month format. Use YYYY-MM"
                )

        results = query.group_by(Expense.category).all()

        return {
            "summary": [
                {
                    "category": result.category,
                    "total_amount": result.total,
                    "transaction_count": result.count
                } for result in results
            ]
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve expense summary"
        )

@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: int,
    update_data: ExpenseUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an expense entry"""
    try:
        expense = db.query(Expense).filter(
            Expense.id == expense_id,
            Expense.user_id == current_user["user_id"]
        ).first()

        if not expense:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Expense entry not found"
            )

        # Validate fields if provided
        if update_data.amount is not None:
            validate_amount(update_data.amount)
        if update_data.category is not None:
            validate_category(update_data.category)
        if update_data.need_or_want is not None:
            validate_need_or_want(update_data.need_or_want)
        if update_data.payment_method is not None:
            validate_payment_method_enum(update_data.payment_method)

        # Update fields
        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(expense, key, value)

        db.commit()
        db.refresh(expense)

        return expense
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update expense entry"
        )

@router.delete("/{expense_id}")
def delete_expense(
    expense_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an expense entry"""
    try:
        expense = db.query(Expense).filter(
            Expense.id == expense_id,
            Expense.user_id == current_user["user_id"]
        ).first()

        if not expense:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Expense entry not found"
            )

        db.delete(expense)
        db.commit()

        return {"message": "Expense entry deleted successfully"}
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete expense entry"
        )