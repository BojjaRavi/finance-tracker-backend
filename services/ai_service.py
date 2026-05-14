import os
from typing import List, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI
import traceback
load_dotenv()


class AIService:

    def __init__(self):

        self.api_key = os.getenv("OPENAI_API_KEY")

        self.base_url = os.getenv(
            "OPENAI_BASE_URL",
            "https://openrouter.ai/api/v1"
        )

        self.client = None

        if self.api_key:
            self.client = OpenAI(
               api_key=self.api_key,
               base_url=self.base_url,
               default_headers={
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Finance Tracker AI"
    }
)

    def is_available(self) -> bool:
        """Check if AI service is configured"""

        return self.client is not None

    def generate_financial_insights(
        self,
        financial_data: Dict[str, Any]
    ) -> List[str]:

        """Generate AI-powered financial insights"""

        if not self.is_available():
            return [
                "AI insights not available. Configure API key."
            ]

        try:

            prompt = f"""
You are a smart Indian financial adviser.

Give very simple and practical financial advice.

The advice should:
- be easy for Indian students and employees
- use simple English
- be short
- be realistic
- sound human
- avoid complicated financial terms

Financial Data:

Total Income: ₹{financial_data.get('total_income', 0):.2f}

Total Expenses: ₹{financial_data.get('total_expenses', 0):.2f}

Savings: ₹{financial_data.get('savings', 0):.2f}

Financial Score:
{financial_data.get('score', 0)}/100

Expense Categories:
{financial_data.get('expense_categories', {})}

Give:
1. One savings advice
2. One spending advice
3. One improvement suggestion

Keep each point under 2 lines.
"""

            response = self.client.chat.completions.create(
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

            content = response.choices[0].message.content

            insights = [
                line.strip("- ").strip()
                for line in content.split("\n")
                if line.strip()
            ]

            return insights[:3]

        except Exception as e:

            print("AI SERVICE ERROR:", e)

            return [
                "Unable to generate AI insights currently."
            ]

    def analyze_spending_patterns(
        self,
        expenses: List[Dict[str, Any]]
    ) -> Dict[str, Any]:

        """Analyze spending patterns"""

        if not self.is_available():
            return {
                "analysis": "AI analysis unavailable."
            }

        try:

            expenses_text = "\n".join([
                f"- {exp['title']}: ${exp['amount']:.2f} ({exp['category']})"
                for exp in expenses[:10]
            ])

            prompt = f"""
            Analyze these recent expenses.

            {expenses_text}

            Provide:
            1. Spending pattern
            2. Concerns
            3. Recommendations
            """

            response = self.client.chat.completions.create(
                model="openai/gpt-3.5-turbo",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=200,
                temperature=0.6
            )

            analysis = response.choices[0].message.content.strip()

            return {
                "analysis": analysis
            }

        except Exception as e:

          

            print("AI SERVICE ERROR:")
            traceback.print_exc()

            return {
                "analysis": "Unable to analyze spending patterns."
            }


