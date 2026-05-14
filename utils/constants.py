# Application constants

# Expense categories
EXPENSE_CATEGORIES = [
    "Food",
    "Transportation",
    "Entertainment",
    "Utilities",
    "Healthcare",
    "Shopping",
    "Education",
    "Travel",
    "Insurance",
    "Other"
]

# Income types
INCOME_TYPES = [
    "salary",
    "freelance",
    "business",
    "investment",
    "other"
]

# Payment methods
PAYMENT_METHODS = [
    "cash",
    "card",
    "upi",
    "bank_transfer"
]

# Financial score thresholds
SCORE_THRESHOLDS = {
    "A": 90,
    "B": 80,
    "C": 70,
    "D": 60,
    "F": 0
}

# Budget alert thresholds
BUDGET_ALERT_THRESHOLDS = {
    "warning": 80,  # Percentage
    "danger": 100   # Percentage
}

# Monthly trend periods
TREND_MONTHS = 6

# Default pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100