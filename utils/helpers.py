from datetime import datetime, timedelta
from typing import Dict, Any
import re

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def format_currency(amount: float) -> str:
    """Format amount as currency string"""
    return f"${amount:,.2f}"

def calculate_percentage(part: float, total: float) -> float:
    """Calculate percentage safely"""
    if total == 0:
        return 0.0
    return (part / total) * 100

def get_date_range_for_month(year: int, month: int) -> tuple:
    """Get start and end date for a given month"""
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = datetime(year, month + 1, 1) - timedelta(days=1)

    return start_date, end_date

def parse_month_string(month_str: str) -> tuple:
    """Parse YYYY-MM string to year and month"""
    try:
        year, month = map(int, month_str.split('-'))
        return year, month
    except ValueError:
        raise ValueError("Invalid month format. Use YYYY-MM")

def generate_month_list(start_month: str, num_months: int = 6) -> list:
    """Generate list of month strings starting from given month"""
    year, month = parse_month_string(start_month)
    months = []

    for i in range(num_months):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month > 12:
            month = 1
            year += 1

    return months

def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safe division that returns default value if denominator is zero"""
    try:
        return numerator / denominator if denominator != 0 else default
    except (ZeroDivisionError, TypeError):
        return default

def round_to_decimals(value: float, decimals: int = 2) -> float:
    """Round float to specified decimal places"""
    return round(value, decimals)

def calculate_trend(current: float, previous: float) -> Dict[str, Any]:
    """Calculate trend between two values"""
    if previous == 0:
        return {
            "change": current,
            "percentage": 0 if current == 0 else 100,
            "direction": "up" if current > 0 else "neutral"
        }

    change = current - previous
    percentage = (change / abs(previous)) * 100

    if change > 0:
        direction = "up"
    elif change < 0:
        direction = "down"
    else:
        direction = "neutral"

    return {
        "change": round(change, 2),
        "percentage": round(percentage, 2),
        "direction": direction
    }