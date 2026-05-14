from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from database.models import Income, Expense, Budget
from typing import Dict, List, Any
from datetime import datetime, timedelta

class AnalyticsService:
    @staticmethod
    def get_user_stats(user_id: int, db: Session) -> Dict[str, Any]:
        """Get comprehensive user financial statistics"""
        # Total income
        total_income = db.query(func.sum(Income.amount)).filter(
            Income.user_id == user_id
        ).scalar() or 0.0

        # Total expenses
        total_expenses = db.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id
        ).scalar() or 0.0

        # Total budget
        total_budget = db.query(func.sum(Budget.limit_amount)).filter(
            Budget.user_id == user_id
        ).scalar() or 0.0

        # Expense categories breakdown
        expense_categories = db.query(
            Expense.category,
            func.sum(Expense.amount).label('total')
        ).filter(Expense.user_id == user_id).group_by(Expense.category).all()

        expense_categories_dict = {cat: total for cat, total in expense_categories}

        # Monthly trend (last 6 months)
        six_months_ago = datetime.utcnow() - timedelta(days=180)

        monthly_income = db.query(
            func.date_trunc('month', Income.date).label('month'),
            func.sum(Income.amount).label('income')
        ).filter(
            Income.user_id == user_id,
            Income.date >= six_months_ago
        ).group_by(func.date_trunc('month', Income.date)).all()

        monthly_expenses = db.query(
            func.date_trunc('month', Expense.date).label('month'),
            func.sum(Expense.amount).label('expenses')
        ).filter(
            Expense.user_id == user_id,
            Expense.date >= six_months_ago
        ).group_by(func.date_trunc('month', Expense.date)).all()

        # Combine monthly data
        monthly_trend = []
        months = set()
        for month, _ in monthly_income + monthly_expenses:
            months.add(month)

        for month in sorted(months):
            income = next((inc for m, inc in monthly_income if m == month), 0)
            expense = next((exp for m, exp in monthly_expenses if m == month), 0)
            monthly_trend.append({
                "month": month.strftime("%Y-%m"),
                "income": income,
                "expenses": expense,
                "savings": income - expense
            })

        return {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "total_budget": total_budget,
            "savings": total_income - total_expenses,
            "expense_categories": expense_categories_dict,
            "monthly_trend": monthly_trend
        }

    @staticmethod
    def calculate_financial_score(user_id: int, db: Session) -> Dict[str, Any]:
        """Calculate financial health score (0-100)"""
        stats = AnalyticsService.get_user_stats(user_id, db)

        score = 100
        factors = {}
        recommendations = []

        # Savings rate (30% of score)
        if stats["total_income"] > 0:
            savings_rate = (stats["savings"] / stats["total_income"]) * 100
            if savings_rate >= 20:
                factors["savings_rate"] = "excellent"
            elif savings_rate >= 10:
                factors["savings_rate"] = "good"
                score -= 5
            elif savings_rate >= 0:
                factors["savings_rate"] = "fair"
                score -= 15
                recommendations.append("Try to save at least 10% of your income")
            else:
                factors["savings_rate"] = "poor"
                score -= 30
                recommendations.append("You're spending more than you earn. Review your expenses.")

        # Expense to income ratio (30% of score)
        if stats["total_income"] > 0:
            expense_ratio = (stats["total_expenses"] / stats["total_income"]) * 100
            if expense_ratio <= 70:
                factors["expense_ratio"] = "excellent"
            elif expense_ratio <= 85:
                factors["expense_ratio"] = "good"
                score -= 5
            elif expense_ratio <= 100:
                factors["expense_ratio"] = "fair"
                score -= 15
                recommendations.append("Keep your expenses below 85% of income")
            else:
                factors["expense_ratio"] = "poor"
                score -= 30

        # Budget utilization (20% of score)
        budgets = db.query(Budget).filter(Budget.user_id == user_id).all()
        budget_score = 0
        if budgets:
            for budget in budgets:
                spent = db.query(func.sum(Expense.amount)).filter(
                    Expense.user_id == user_id,
                    Expense.category == budget.category,
                    extract('month', Expense.date) == int(budget.month.split('-')[1]),
                    extract('year', Expense.date) == int(budget.month.split('-')[0])
                ).scalar() or 0

                if spent <= budget.limit_amount:
                    budget_score += 1
                elif spent <= budget.limit_amount * 1.1:
                    budget_score += 0.5

            budget_percentage = (budget_score / len(budgets)) * 100
            if budget_percentage >= 80:
                factors["budget_adherence"] = "excellent"
            elif budget_percentage >= 60:
                factors["budget_adherence"] = "good"
                score -= 5
            else:
                factors["budget_adherence"] = "needs_improvement"
                score -= 15
                recommendations.append("You're exceeding your budget limits. Review your spending.")
        else:
            factors["budget_adherence"] = "no_budgets"
            score -= 10
            recommendations.append("Create budgets for your expense categories")

        # Diversity of income (10% of score)
        income_sources = db.query(Income.income_type).filter(
            Income.user_id == user_id
        ).distinct().count()

        if income_sources >= 3:
            factors["income_diversity"] = "excellent"
        elif income_sources >= 2:
            factors["income_diversity"] = "good"
            score -= 2
        elif income_sources == 1:
            factors["income_diversity"] = "fair"
            score -= 5
            recommendations.append("Consider diversifying your income sources")

        # Determine grade
        if score >= 90:
            grade = "A"
        elif score >= 80:
            grade = "B"
        elif score >= 70:
            grade = "C"
        elif score >= 60:
            grade = "D"
        else:
            grade = "F"

        return {
            "score": max(0, min(100, score)),
            "grade": grade,
            "factors": factors,
            "recommendations": recommendations
        }