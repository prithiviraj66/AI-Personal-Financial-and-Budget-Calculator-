from app import app, db, User, Income, Expense, UserProfile
from datetime import datetime
from werkzeug.security import generate_password_hash

with app.app_context():
    # Ensure tables exist
    db.create_all()
    
    # Create a test user
    dummy_user = User(username="test_user", password_hash=generate_password_hash("test_password"))
    db.session.add(dummy_user)
    db.session.commit()
    
    # Check if we can add an income linked to the user
    dummy_income = Income(user_id=dummy_user.id, source="Test Salary", amount=5000.0, category="Salary")
    db.session.add(dummy_income)
    db.session.commit()
    print("Successfully added income to DB")
    
    # verify
    incomes = Income.query.all()
    print(f"Total income entries: {len(incomes)}")
    
    # cleanup test data
    db.session.delete(dummy_income)
    db.session.delete(dummy_user)
    db.session.commit()
    print("Cleanup successful")
