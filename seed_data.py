from app import app, db, User, UserProfile, Expense, FinancialGoal, Income
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
import random

def seed_database():
    with app.app_context():
        # Drop and create tables
        db.drop_all()
        db.create_all()
        
        # Add User
        u = User(username="alex", password_hash=generate_password_hash("password"))
        db.session.add(u)
        db.session.commit()
        
        # Add User Profile
        user = UserProfile(user_id=u.id, name="Alex Johnson", monthly_income=6500.0)
        db.session.add(user)
        
        # Add Income History (last 3 months)
        income_sources = [("Main Salary", "Salary", 5000), ("Freelance Project", "Freelance", 1200), ("Stock Dividends", "Investment", 300)]
        for i in range(3, -1, -1):
            month_date = datetime.now() - timedelta(days=i*30)
            for source, cat, amt in income_sources:
                monthly = (cat == "Salary") # Mark salary as monthly
                inc = Income(user_id=u.id, source=source, category=cat, amount=amt + (random.random() * 200 - 100), date=month_date, is_monthly=monthly)
                db.session.add(inc)
        
        # Add Expenses for the last 6 months to train the "ML" model
        categories = ["Food", "Rent", "Travel", "Shopping", "Entertainment", "Healthcare"]
        base_expense = 2500
        
        for i in range(6, -1, -1): # 6 months ago to now
            month_date = datetime.now() - timedelta(days=i*30)
            # Add some randomness to expenses
            monthly_total = base_expense + (random.random() * 1000)
            
            # Split monthly total into categories
            for cat in categories:
                amount = monthly_total / len(categories) + (random.random() * 100 - 50)
                monthly = (cat in ["Rent", "Healthcare"]) # Mark rent and healthcare as monthly
                exp = Expense(user_id=u.id, category=cat, amount=max(0, amount), date=month_date, description=f"Monthly {cat}", is_monthly=monthly)
                db.session.add(exp)
        
        # Add Goals
        goals = [
            FinancialGoal(user_id=u.id, goal_name="Dream Car", target_amount=45000, current_savings=12000, 
                         target_date=datetime.now() + timedelta(days=24*30)),
            FinancialGoal(user_id=u.id, goal_name="Euro Trip", target_amount=8000, current_savings=3500, 
                         target_date=datetime.now() + timedelta(days=8*30)),
            FinancialGoal(user_id=u.id, goal_name="Emergency Fund", target_amount=15000, current_savings=9000, 
                         target_date=datetime.now() + timedelta(days=12*30))
        ]
        db.session.add_all(goals)
        
        db.session.commit()
        print("Database seeded successfully with historical data!")

if __name__ == "__main__":
    seed_database()
