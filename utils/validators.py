from typing import Optional
from fastapi import HTTPException, status
from utils.constants import EXPENSE_CATEGORIES, PAYMENT_METHODS
from database.models import IncomeType, NeedOrWant, PaymentMethod

def validate_amount(amount: float) -> float:
    """Validate that amount is positive"""
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    return amount

def validate_category(category: str, allowed_categories: list = None) -> str:
    """Validate expense category"""
    if allowed_categories is None:
        allowed_categories = EXPENSE_CATEGORIES

    if category not in allowed_categories:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid category. Allowed: {', '.join(allowed_categories)}"
        )
    return category

def validate_payment_method(payment_method: str) -> str:
    """Validate payment method"""
    if payment_method not in PAYMENT_METHODS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid payment method. Allowed: {', '.join(PAYMENT_METHODS)}"
        )
    return payment_method

def validate_month_format(month: str) -> str:
    """Validate month format (YYYY-MM)"""
    import re
    if not re.match(r'^\d{4}-\d{2}$', month):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Month must be in YYYY-MM format"
        )

    # Validate year and month ranges
    year, month_num = map(int, month.split('-'))
    if not (2000 <= year <= 2100) or not (1 <= month_num <= 12):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid year or month range"
        )

    return month

def validate_income_type(income_type: IncomeType) -> IncomeType:
    """Validate income type enum"""
    if not isinstance(income_type, IncomeType):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid income type"
        )
    return income_type

def validate_need_or_want(need_or_want: NeedOrWant) -> NeedOrWant:
    """Validate need or want enum"""
    if not isinstance(need_or_want, NeedOrWant):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid need_or_want value"
        )
    return need_or_want

def validate_payment_method_enum(payment_method: PaymentMethod) -> PaymentMethod:
    """Validate payment method enum"""
    if not isinstance(payment_method, PaymentMethod):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payment method"
        )
    return payment_method

def validate_string_length(value: str, field_name: str, min_length: int = 1, max_length: int = 255) -> str:
    """Validate string length"""
    if len(value.strip()) < min_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} must be at least {min_length} characters long"
        )
    if len(value) > max_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} must be no more than {max_length} characters long"
        )
    return value.strip()

def validate_user_ownership(user_id: int, resource_user_id: int, resource_name: str = "resource"):
    """Validate that user owns the resource"""
    if user_id != resource_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"You don't have permission to access this {resource_name}"
        )