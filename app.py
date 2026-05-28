import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from models import db, User, UserProfile, Expense, FinancialGoal, Income
from ml_module import predict_future_expense, analyze_risk_profile, suggest_investments, get_ai_advice
from datetime import datetime, timedelta
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.urandom(24)

db.init_app(app)

# Flask-Login setup
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialize database
with app.app_context():
    # Ensure instance directory exists for SQLite
    if not os.path.exists(app.instance_path):
        os.makedirs(app.instance_path)
    
    # Reset database to apply schema changes (Comment out after first run)
    # WARNING: This clears all data as agreed with the user.
    # db.drop_all() 
    db.create_all()

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        print(f"DEBUG: Login attempt for username: '{username}'")
        user = User.query.filter_by(username=username).first()
        print(f"DEBUG: User found in DB: {user is not None}")
        if user:
            is_valid = check_password_hash(user.password_hash, password)
            print(f"DEBUG: Password valid: {is_valid}")
            if is_valid:
                login_user(user)
                print("DEBUG: login_user called successfully. Redirecting to dashboard...")
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password')
        else:
            flash('Invalid username or password')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
        else:
            new_user = User(username=username, 
                          password_hash=generate_password_hash(password))
            db.session.add(new_user)
            db.session.commit()
            
            # Create profile
            profile = UserProfile(user_id=new_user.id, name=name)
            db.session.add(profile)
            db.session.commit()
            
            login_user(new_user)
            return redirect(url_for('dashboard'))
            
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def dashboard():
    user = current_user.profile
    now = datetime.now()
    start_of_month = datetime(now.year, now.month, 1)
    
    # Filter expenses and income for the current user and current month
    expenses = Expense.query.filter(Expense.user_id == current_user.id, Expense.date >= start_of_month).all()
    incomes = Income.query.filter(Income.user_id == current_user.id, Income.date >= start_of_month).all()
    goals = FinancialGoal.query.filter_by(user_id=current_user.id).all()
    
    # Calculate goal metrics for display
    for goal in goals:
        remaining = goal.target_amount - goal.current_savings
        months_left = (goal.target_date - datetime.now()).days / 30
        months_left = max(1, months_left)
        goal.monthly_required = remaining / months_left
        goal.progress = (goal.current_savings / goal.target_amount) * 100 if goal.target_amount > 0 else 0
    
    total_expenses = sum(exp.amount for exp in expenses)
    total_income = sum(inc.amount for inc in incomes)
    
    if total_income == 0:
        total_income = user.monthly_income if user else 0

    balance = total_income - total_expenses
    
    # ML Prediction (using all historical data for user)
    all_expenses = Expense.query.filter_by(user_id=current_user.id).all()
    historical_data = [{'date': exp.date, 'amount': exp.amount} for exp in all_expenses]
    predicted_next_month = predict_future_expense(historical_data)
    
    # Risk Analysis
    risk_level = analyze_risk_profile(total_income, total_expenses)
    
    # Expense categories for charts
    cat_summary = {}
    for exp in expenses:
        cat_summary[exp.category] = cat_summary.get(exp.category, 0) + exp.amount

    # AI Advice (Initial summary)
    user_data = {
        'name': user.name if user else "User",
        'income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'categories': cat_summary,
        'goals': [g.goal_name for g in goals]
    }
    ai_advice = get_ai_advice(user_data)
        
    # Calculate Financial Health Score (0-100)
    health_score = 50 # Base
    if total_income > 0:
        savings_ratio = (total_income - total_expenses) / total_income
        health_score += savings_ratio * 40 # Up to +40 for high savings
    
    # Bonus for goals (avg progress)
    if goals:
        avg_progress = sum((g.current_savings / g.target_amount * 100 if g.target_amount > 0 else 0) for g in goals) / len(goals)
        health_score += (avg_progress / 100) * 10
    
    health_score = max(5, min(100, health_score)) # Clamp
    
    # Recent Activity Feed (Last 5 transactions)
    recent_expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).limit(5).all()
    recent_income = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc()).limit(5).all()
    
    activity = []
    for e in recent_expenses:
        activity.append({'type': 'Expense', 'category': e.category, 'amount': e.amount, 'date': e.date})
    for i in recent_income:
        activity.append({'type': 'Income', 'category': i.category, 'amount': i.amount, 'date': i.date})
    
    activity.sort(key=lambda x: x['date'], reverse=True)
    activity = activity[:5] # Top 5 total

    return render_template('dashboard.html', 
                          user=user, 
                          total_income=total_income,
                          total_expenses=total_expenses, 
                          balance=balance, 
                          predicted=predicted_next_month,
                          risk_level=risk_level,
                          ai_advice=ai_advice,
                          categories=cat_summary,
                          goals=goals,
                          health_score=round(health_score),
                          activity=activity,
                          datetime=datetime)

@app.route('/api/chat', methods=['POST'])
@login_required
def ai_chat():
    data = request.json
    user_query = data.get('query')
    
    now = datetime.now()
    start_of_month = datetime(now.year, now.month, 1)
    expenses = Expense.query.filter(Expense.user_id == current_user.id, Expense.date >= start_of_month).all()
    incomes = Income.query.filter(Income.user_id == current_user.id, Income.date >= start_of_month).all()
    goals = FinancialGoal.query.filter_by(user_id=current_user.id).all()
    
    total_expenses = sum(exp.amount for exp in expenses)
    total_income = sum(inc.amount for inc in incomes)
    balance = total_income - total_expenses
    
    cat_summary = {}
    for exp in expenses:
        cat_summary[exp.category] = cat_summary.get(exp.category, 0) + exp.amount

    user_data = {
        'name': current_user.profile.name if current_user.profile else "User",
        'income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'categories': cat_summary,
        'goals': [g.goal_name for g in goals]
    }
    
    response_text = get_ai_advice(user_data, user_query)
    return jsonify({"response": response_text})

@app.route('/budget')
@login_required
def budget_planner():
    user = current_user.profile
    # Fetch current month stats for comparison
    now = datetime.now()
    start_of_month = datetime(now.year, now.month, 1)
    expenses = Expense.query.filter(Expense.user_id == current_user.id, Expense.date >= start_of_month).all()
    
    cat_summary = {}
    for exp in expenses:
        cat_summary[exp.category] = cat_summary.get(exp.category, 0) + exp.amount
        
    return render_template('budget.html', user=user, current_expenses=cat_summary)

@app.route('/expenses', methods=['GET', 'POST'])
@login_required
def manage_expenses():
    if request.method == 'POST':
        category = request.form.get('category')
        amount = float(request.form.get('amount'))
        description = request.form.get('description')
        is_monthly = request.form.get('is_monthly') == 'on'
        new_expense = Expense(user_id=current_user.id, category=category, amount=amount, description=description, is_monthly=is_monthly)
        db.session.add(new_expense)
        db.session.commit()
        return redirect(url_for('manage_expenses'))
        
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    user = current_user.profile
    return render_template('expenses.html', expenses=expenses, user=user)

@app.route('/income', methods=['GET', 'POST'])
@login_required
def manage_income():
    if request.method == 'POST':
        source = request.form.get('source')
        amount = float(request.form.get('amount'))
        category = request.form.get('category')
        is_monthly = request.form.get('is_monthly') == 'on'
        new_income = Income(user_id=current_user.id, source=source, amount=amount, category=category, is_monthly=is_monthly)
        db.session.add(new_income)
        db.session.commit()
        return redirect(url_for('manage_income'))
        
    incomes = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc()).all()
    user = current_user.profile
    return render_template('income.html', incomes=incomes, user=user)

@app.route('/goals', methods=['GET', 'POST'])
@login_required
def manage_goals():
    if request.method == 'POST':
        name = request.form.get('goal_name')
        target = float(request.form.get('target_amount'))
        current = float(request.form.get('current_savings', 0))
        duration_months = int(request.form.get('duration_months', 12))
        
        target_date = datetime.now() + timedelta(days=duration_months * 30)
        new_goal = FinancialGoal(user_id=current_user.id, goal_name=name, target_amount=target, 
                                current_savings=current, target_date=target_date)
        db.session.add(new_goal)
        db.session.commit()
        return redirect(url_for('manage_goals'))
        
    goals = FinancialGoal.query.filter_by(user_id=current_user.id).all()
    # Adding calculated field for frontend
    for goal in goals:
        # Monthly Saving = (Target Amount – Current Savings) / Duration (months)
        remaining = goal.target_amount - goal.current_savings
        # Approximate months from today
        months_left = (goal.target_date - datetime.now()).days / 30
        months_left = max(1, months_left)
        goal.monthly_required = remaining / months_left
        goal.progress = (goal.current_savings / goal.target_amount) * 100 if goal.target_amount > 0 else 0
        
    return render_template('goals.html', goals=goals)

@app.route('/update_goal/<int:goal_id>', methods=['POST'])
@login_required
def update_goal(goal_id):
    goal = FinancialGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()
    new_savings = float(request.form.get('current_savings'))
    goal.current_savings = new_savings
    db.session.commit()
    return redirect(url_for('manage_goals'))

@app.route('/delete_income/<int:income_id>')
@login_required
def delete_income(income_id):
    income = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()
    db.session.delete(income)
    db.session.commit()
    return redirect(url_for('manage_income'))

@app.route('/delete_expense/<int:expense_id>')
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    return redirect(url_for('manage_expenses'))

@app.route('/delete_goal/<int:goal_id>')
@login_required
def delete_goal(goal_id):
    goal = FinancialGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()
    db.session.delete(goal)
    db.session.commit()
    return redirect(url_for('manage_goals'))

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    user = current_user.profile
    if request.method == 'POST':
        name = request.form.get('name')
        monthly_income = float(request.form.get('monthly_income', 0))
        
        user.name = name
        user.monthly_income = monthly_income
        db.session.commit()
        flash('Profile updated successfully!')
        return redirect(url_for('settings'))
        
    return render_template('settings.html', user=user)

if __name__ == '__main__':
    app.run(debug=True)
