from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from database.models import (
    Expense,
    Budget,
    AIAdviceLog
)

from services.analytics_service import AnalyticsService

from typing import List, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI

import os

load_dotenv()


class AdviceService:

    @staticmethod
    def generate_ai_advice(
        user_id: int,
        db: Session
    ) -> List[Dict[str, Any]]:

        """
        Generate AI-powered financial advice
        """

        # Get analytics data
        stats = AnalyticsService.get_user_stats(
            user_id,
            db
        )

        score_data = AnalyticsService.calculate_financial_score(
            user_id,
            db
        )

        # Get recent expenses
        recent_expenses = db.query(Expense).filter(
            Expense.user_id == user_id
        ).order_by(
            Expense.date.desc()
        ).limit(10).all()

        # Get budgets
        budgets = db.query(Budget).filter(
            Budget.user_id == user_id
        ).all()

        # Build context
        context = {
            "stats": stats,
            "score": score_data,
            "recent_expenses": [
                {
                    "title": exp.title,
                    "category": exp.category,
                    "amount": exp.amount,
                    "need_or_want": exp.need_or_want.value,
                    "date": exp.date.strftime("%Y-%m-%d")
                }
                for exp in recent_expenses
            ],
            "budgets": [
                {
                    "category": budget.category,
                    "limit": budget.limit_amount,
                    "month": budget.month
                }
                for budget in budgets
            ]
        }

        advice_list = []

        # Rule-based advice
        rule_based_advice = AdviceService._generate_rule_based_advice(
            context
        )

        advice_list.extend(rule_based_advice)

        # AI advice
        ai_advice = AdviceService._generate_openai_advice(
            context
        )

        if ai_advice:
            advice_list.extend(ai_advice)

        # Save advice history
        for advice in advice_list:

            advice_log = AIAdviceLog(
                user_id=user_id,
                advice=advice["advice"]
            )

            db.add(advice_log)

        db.commit()

        return advice_list

    @staticmethod
    def _generate_rule_based_advice(
        context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:

        """
        Generate simple rule-based advice
        """

        advice_list = []

        stats = context["stats"]
        score_data = context["score"]

        total_income = stats["total_income"]
        total_expenses = stats["total_expenses"]
        savings = stats["savings"]

        # Savings advice
        if savings < 0:

            advice_list.append({
                "advice": (
                    "You are spending more than your income. "
                    "Try reducing unnecessary expenses."
                ),
                "category": "savings",
                "priority": "high",
                "actionable": True
            })

        elif total_income > 0 and (
            savings / total_income
        ) < 0.10:

            advice_list.append({
                "advice": (
                    "Try saving at least 10% of your monthly income "
                    "for emergencies."
                ),
                "category": "savings",
                "priority": "medium",
                "actionable": True
            })

        # Food expense advice
        expense_categories = stats["expense_categories"]

        if "Food" in expense_categories:

            food_expense = expense_categories["Food"]

            if total_expenses > 0 and (
                food_expense / total_expenses
            ) > 0.30:

                advice_list.append({
                    "advice": (
                        "Your food expenses are high. "
                        "Try eating outside less frequently."
                    ),
                    "category": "food",
                    "priority": "medium",
                    "actionable": True
                })

        # Budget advice
        for budget in context["budgets"]:

            spent = 0

            for expense in context["recent_expenses"]:

                if expense["category"] == budget["category"]:

                    expense_month = expense["date"][:7]

                    if expense_month == budget["month"]:
                        spent += expense["amount"]

            if spent > budget["limit"]:

                advice_list.append({
                    "advice": (
                        f"You crossed your "
                        f"{budget['category']} budget limit."
                    ),
                    "category": "budget",
                    "priority": "high",
                    "actionable": True
                })

        # Financial score advice
        if score_data["grade"] in ["D", "F"]:

            advice_list.append({
                "advice": (
                    f"Your financial score is "
                    f"{score_data['score']}/100. "
                    f"Try improving savings and budgeting."
                ),
                "category": "overall",
                "priority": "high",
                "actionable": False
            })

        return advice_list

    @staticmethod
    def _generate_openai_advice(
        context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:

        """
        Generate AI advice using OpenRouter/OpenAI
        """

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            return []

        try:

            client = OpenAI(
                api_key=api_key,
                base_url=os.getenv(
                    "OPENAI_BASE_URL",
                    "https://openrouter.ai/api/v1"
                ),
                default_headers={
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "Finance Tracker"
                }
            )

            prompt = f"""
You are a smart Indian financial adviser.

Give very simple and practical financial advice.

The advice should:
- be easy for Indian students and employees
- use simple English
- be short
- be realistic
- avoid complicated financial terms

Financial Data:

Total Income:
₹{context['stats']['total_income']:.2f}

Total Expenses:
₹{context['stats']['total_expenses']:.2f}

Savings:
₹{context['stats']['savings']:.2f}

Financial Score:
{context['score']['score']}/100

Recent Expenses:
{chr(10).join([
f"- {exp['title']}: ₹{exp['amount']:.2f} ({exp['category']})"
for exp in context['recent_expenses'][:5]
])}

Give:
1. One savings advice
2. One spending advice
3. One improvement suggestion
"""

            response = client.chat.completions.create(
                model="openai/gpt-3.5-turbo",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=250,
                temperature=0.7
            )

            ai_text = response.choices[0].message.content.strip()

            advice_list = []

            lines = ai_text.split("\n")

            for line in lines:

                clean_line = line.strip()

                if clean_line:

                    advice_list.append({
                        "advice": clean_line,
                        "category": "ai",
                        "priority": "medium",
                        "actionable": True
                    })

            return advice_list

        except Exception as e:

            print("OPENROUTER ERROR:", e)

            return []

    @staticmethod
    def get_advice_history(
        user_id: int,
        db: Session,
        limit: int = 10
    ) -> List[Dict[str, Any]]:

        """
        Get advice history
        """

        advice_logs = db.query(AIAdviceLog).filter(
            AIAdviceLog.user_id == user_id
        ).order_by(
            AIAdviceLog.created_at.desc()
        ).limit(limit).all()

        return [
            {
                "id": log.id,
                "advice": log.advice,
                "created_at": log.created_at
            }
            for log in advice_logs
        ]