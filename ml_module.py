import numpy as np
from sklearn.linear_model import LinearRegression
import pandas as pd
from datetime import datetime
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini Client
api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL", "gemini-flash-latest")

if api_key:
    client = genai.Client(api_key=api_key)
else:
    client = None

def predict_future_expense(historical_expenses):
    """
    Predicts the next month's total expense based on historical data.
    """
    if not historical_expenses or len(historical_expenses) < 2:
        return 0.0
    
    df = pd.DataFrame(historical_expenses)
    df['date'] = pd.to_datetime(df['date'])
    df['year_month'] = df['date'].dt.to_period('M')
    
    monthly_data = df.groupby('year_month')['amount'].sum().reset_index()
    monthly_data['month_index'] = np.arange(len(monthly_data))
    
    X = monthly_data[['month_index']]
    y = monthly_data['amount']
    
    model_lr = LinearRegression()
    model_lr.fit(X, y)
    
    next_month_index = len(monthly_data)
    prediction = model_lr.predict([[next_month_index]])
    
    return float(max(0, prediction[0]))

def get_ai_advice(user_financial_data, user_query=None):
    """
    Uses Gemini AI to provide personalized financial advice.
    """
    if not client:
        return get_mock_advice(user_financial_data, user_query)

    # ... (rest of the prompt logic) ...
    context = f"""
    You are a professional AI Financial Advisor. 
    User Profile: {user_financial_data.get('name')}
    Monthly Income: ₹{user_financial_data.get('income')}
    Actual Expenses this month: ₹{user_financial_data.get('total_expenses')}
    Current Balance: ₹{user_financial_data.get('balance')}
    Spending breakdown by category: {user_financial_data.get('categories')}
    Financial Goals: {user_financial_data.get('goals')}
    
    Rules for Advice:
    1. Be professional, encouraging, and data-driven.
    2. Provide specific, actionable tips (e.g., 'You spent 40% on Dining, try to limit it to 25%').
    3. Suggest small investment steps based on their balance.
    4. Keep it concise.
    """

    prompt = context
    if user_query:
        prompt += f"\nUser Question: {user_query}"
    else:
        prompt += "\nProvide a general financial health summary and 3 key recommendations."

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )
        return response.text
    except Exception as e:
        error_msg = str(e)
        if "API_KEY_INVALID" in error_msg or "400" in error_msg:
            return get_mock_advice(user_financial_data, user_query) + "\n\n*(Note: Your current API key was rejected by Gemini. Please check your .env file!)*"
        return f"Error connecting to Gemini AI: {error_msg}"

def get_mock_advice(user_data, query=None):
    """
    Returns simulated financial advice for demo purposes.
    """
    if query:
        return "I'm currently in [Demo Mode] because no Gemini API key is found. To get real-time intelligent answers to this specific question, please add your API key to the .env file!"
    
    income = user_data.get('income', 0)
    expenses = user_data.get('total_expenses', 0)
    balance = user_data.get('balance', 0)
    
    advice = f"✨ **Demo Mode Active**\n\nBased on your balance of ₹{balance}, you're in a stable position. "
    if expenses > income * 0.7:
        advice += "Warning: Your expenses are quite high relative to your income. I recommend cutting down on discretionary 'Wants' by 15% next month. "
    else:
        advice += "Great job maintaining a healthy surplus! You could consider putting ₹{:.0f} into a diversified index fund this month.".format(balance * 0.2)
    
    advice += "\n\n**Top 3 Tips for You:**\n"
    advice += "1. Review your recurring subscriptions.\n"
    advice += "2. Aim to save 20% of your income consistently.\n"
    advice += "3. Add a Gemini API key to unlock my full machine-learning brain! 💠"
    
    return advice

def analyze_risk_profile(income, total_expenses):
    """
    Analyzes the user's financial risk level based on income and expenses.
    """
    if income == 0:
        return "High" if total_expenses > 0 else "Low"
    
    ratio = total_expenses / income
    
    if ratio < 0.4:
        return "Low"
    elif ratio < 0.7:
        return "Medium"
    else:
        return "High"

def suggest_investments(risk_profile):
    """
    Provides investment suggestions based on the user's risk profile.
    """
    suggestions = {
        "Low": [
            "High-yield savings accounts",
            "Government bonds",
            "Fixed deposits (FDs)",
            "Diversified index funds"
        ],
        "Medium": [
            "Balanced mutual funds",
            "Blue-chip stocks",
            "Real estate investment trusts (REITs)",
            "Growth index funds"
        ],
        "High": [
            "Growth-oriented stocks",
            "Cryptocurrency (small percentage)",
            "Venture capital funds",
            "Aggressive mutual funds"
        ]
    }
    return suggestions.get(risk_profile, ["Consult a financial advisor"])
