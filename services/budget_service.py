from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from database.models import Budget, Expense

from schemas.budget_schema import (
    BudgetCreate,
    BudgetUpdate,
    BudgetWithSpent
)

from typing import List

from fastapi import HTTPException, status


class BudgetService:

    @staticmethod
    def create_budget(
        user_id: int,
        budget_data: BudgetCreate,
        db: Session
    ) -> Budget:

        existing_budget = db.query(Budget).filter(
            Budget.user_id == user_id,
            func.lower(Budget.category) == func.lower(
                budget_data.category
            ),
            Budget.month == budget_data.month
        ).first()

        if existing_budget:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Budget already exists for "
                    f"{budget_data.category} "
                    f"in {budget_data.month}"
                )
            )

        new_budget = Budget(
            user_id=user_id,
            category=budget_data.category,
            limit_amount=budget_data.limit_amount,
            month=budget_data.month
        )

        db.add(new_budget)
        db.commit()
        db.refresh(new_budget)

        return new_budget

    @staticmethod
    def get_user_budgets(
        user_id: int,
        db: Session,
        month: str = None
    ) -> List[BudgetWithSpent]:

        query = db.query(Budget).filter(
            Budget.user_id == user_id
        )

        if month:
            query = query.filter(Budget.month == month)

        budgets = query.all()

        budgets_with_spent = []

        for budget in budgets:

            year, month_num = budget.month.split("-")

            spent_amount = db.query(
                func.sum(Expense.amount)
            ).filter(
                Expense.user_id == user_id,
                func.lower(Expense.category)
                == func.lower(budget.category),

                extract('month', Expense.date)
                == int(month_num),

                extract('year', Expense.date)
                == int(year)

            ).scalar() or 0.0

            remaining_amount = (
                budget.limit_amount - spent_amount
            )

            percentage_used = (
                (spent_amount / budget.limit_amount) * 100
                if budget.limit_amount > 0
                else 0
            )

            budgets_with_spent.append(
                BudgetWithSpent(
                    id=budget.id,
                    user_id=budget.user_id,
                    category=budget.category,
                    limit_amount=budget.limit_amount,
                    month=budget.month,
                    spent_amount=spent_amount,
                    remaining_amount=remaining_amount,
                    percentage_used=percentage_used
                )
            )

        return budgets_with_spent

    @staticmethod
    def update_budget(
        user_id: int,
        budget_id: int,
        update_data: BudgetUpdate,
        db: Session
    ) -> Budget:

        budget = db.query(Budget).filter(
            Budget.id == budget_id,
            Budget.user_id == user_id
        ).first()

        if not budget:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Budget not found"
            )

        for key, value in update_data.model_dump(
            exclude_unset=True
        ).items():

            setattr(budget, key, value)

        db.commit()
        db.refresh(budget)

        return budget

    @staticmethod
    def delete_budget(
        user_id: int,
        budget_id: int,
        db: Session
    ) -> dict:

        budget = db.query(Budget).filter(
            Budget.id == budget_id,
            Budget.user_id == user_id
        ).first()

        if not budget:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Budget not found"
            )

        db.delete(budget)

        db.commit()

        return {
            "message": "Budget deleted successfully"
        }

    @staticmethod
    def get_budget_alerts(
        user_id: int,
        db: Session
    ) -> List[dict]:

        budgets = BudgetService.get_user_budgets(
            user_id,
            db
        )

        alerts = []

        for budget in budgets:

            if budget.percentage_used >= 100:

                alerts.append({
                    "type": "exceeded",
                    "category": budget.category,
                    "message":
                        f"You've exceeded your "
                        f"{budget.category} budget by "
                        f"${(budget.spent_amount - budget.limit_amount):.2f}",
                    "severity": "high"
                })

            elif budget.percentage_used >= 80:

                alerts.append({
                    "type": "warning",
                    "category": budget.category,
                    "message":
                        f"You're {budget.percentage_used:.1f}% "
                        f"through your {budget.category} budget. "
                        f"${budget.remaining_amount:.2f} remaining.",
                    "severity": "medium"
                })

        if not alerts:

            return [{
                "type": "safe",
                "message": "All budgets are under control",
                "severity": "low"
            }]

        return alerts