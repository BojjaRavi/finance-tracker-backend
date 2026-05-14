from database.database import SessionLocal
from database.models import User, Income, Expense, Budget
from auth.hashing import Hash
import datetime

def seed_database():
    db = SessionLocal()
    try:
        # Check if data already exists
        if db.query(User).first():
            print("Database already seeded")
            return

        # Create a sample user
        hashed_password = Hash.bcrypt("pass123")  # Shorter password
        user = User(
            name="John Doe",
            email="john@example.com",
            password=hashed_password
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # Sample incomes
        incomes = [
            Income(user_id=user.id, source="Salary", amount=5000.00, income_type="salary"),
            Income(user_id=user.id, source="Freelance", amount=1000.00, income_type="freelance"),
        ]
        for income in incomes:
            db.add(income)

        # Sample expenses
        expenses = [
            Expense(
                user_id=user.id,
                title="Grocery Shopping",
                category="Food",
                amount=150.00,
                description="Weekly groceries",
                need_or_want="need",
                payment_method="card"
            ),
            Expense(
                user_id=user.id,
                title="Movie Tickets",
                category="Entertainment",
                amount=25.00,
                description="Cinema tickets",
                need_or_want="want",
                payment_method="cash"
            ),
            Expense(
                user_id=user.id,
                title="Electricity Bill",
                category="Utilities",
                amount=80.00,
                description="Monthly electricity bill",
                need_or_want="need",
                payment_method="upi"
            ),
        ]
        for expense in expenses:
            db.add(expense)

        # Sample budgets
        budgets = [
            Budget(user_id=user.id, category="Food", limit_amount=500.00, month="2024-01"),
            Budget(user_id=user.id, category="Entertainment", limit_amount=200.00, month="2024-01"),
            Budget(user_id=user.id, category="Utilities", limit_amount=300.00, month="2024-01"),
        ]
        for budget in budgets:
            db.add(budget)

        db.commit()
        print("Database seeded successfully")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()