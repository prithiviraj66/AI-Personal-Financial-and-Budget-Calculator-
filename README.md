#  AI-Powered Personal Financial & Budget Calculator

An AI-powered personal finance management and budget tracking platform that provides smart financial insights, interactive chat advice, and predictive expense forecasting. Instead of just logging transactions, the system leverages Machine Learning to predict future expenses and uses Generative AI (Gemini) to deliver tailored financial advice and answer custom user queries.

---

## Overview & Screenshots

| Login / Register Page | Dashboard Overview |
<img width="1918" height="1078" alt="Screenshot 2026-07-11 161526" src="https://github.com/user-attachments/assets/844922d6-d13e-41ec-b033-7bd90069dae1" />
<img width="1918" height="1078" alt="Screenshot 2026-07-11 161405" src="https://github.com/user-attachments/assets/94d5afdd-888c-4284-9e77-a07c7f09fb8d" />


| Budget Planner | Financial Goals Tracker |
<img width="1918" height="1078" alt="Screenshot 2026-07-11 161446" src="https://github.com/user-attachments/assets/9419045b-8820-43a6-a073-5c1c92532d22" />
<img width="1917" height="1078" alt="Screenshot 2026-07-11 161456" src="https://github.com/user-attachments/assets/4e896e19-36ee-4be1-b734-41169ef9d2e5" />


---

##  Features

###  Dashboard Module
* Secure user registration and authentication session login.
* Algorithmic **Financial Health Score** based on savings ratios and goal completion rates.
* Instant overview of current month's total Income, Expense, and net Balance.
* Recent Activity Feed detailing the latest 5 transactions.
* Interactive AI recommendations pane displaying key financial steps.

### Income & Expense Tracker
* Log income sources with categories (Salary, Freelance, Investment, etc.).
* Track expenses across multiple categories (Rent, Food, Travel, Shopping, Healthcare, etc.).
* Support recurring monthly flags for bills and rent.
* Interactive lists to easily manage (add/delete) transactions.

### Financial Goals Module
* Set specific targets (e.g., Emergency Fund, Vacation, Dream Car).
* Auto-calculates required monthly savings to achieve each goal on time.
* Interactive progress bars showing the savings completion percentage.
* Direct updating of current savings amounts per goal.

###  AI Advisory & Forecasting
* **Gemini Financial Advisor**: Generates automated, context-aware suggestions based on user income, actual expenses, and category breakdowns.
* **Interactive AI Chat**: Ask questions about your personal budget or seek investment advice.
* **ML Expense Predictor**: Standard linear regression model that forecasts next month's expenses using historical spending records.

---

##  Technology Stack

| Category | Technologies |
| :--- | :--- |
| **Backend** | Python, Flask |
| **Database** | SQLite, SQLAlchemy |
| **Authentication** | Flask-Login |
| **Machine Learning** | Scikit-learn (Linear Regression) |
| **AI Integration** | Google GenAI SDK (Gemini API) |
| **Data Processing** | Pandas, Numpy |
| **Frontend** | HTML, CSS, JavaScript, Jinja2 |

---

##  Project Structure

```text
AI-Personal-Financial-and-Budget-Calculator/
│
├── instance/                 # Local SQLite database files
├── static/                   # CSS, JS, and UI design assets
├── templates/                # HTML pages (dashboard, budget, login, etc.)
├── app.py                    # Flask application core entry point & routing
├── ml_module.py              # ML linear regression & Gemini client integration
├── models.py                 # SQLite database schemas and models
├── seed_data.py              # DB seeding script with mock users & transaction logs
├── test_db.py                # Database connectivity test script
├── test_render.py            # Route rendering verification script
├── requirements.txt          # Dependency list
├── .env                      # Environment variables configuration
└── README.md                 # Project documentation
```

---

##  Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/AI-Personal-Financial-and-Budget-Calculator.git
```

### 2. Navigate to the Project
```bash
cd AI-Personal-Financial-and-Budget-Calculator
```

### 3. Create & Activate Virtual Environment

* **On Windows:**
  ```powershell
  python -m venv venv
  venv\Scripts\activate
  ```

* **On Linux / macOS:**
  ```bash
  python -m venv venv
  source venv/bin/activate
  ```

### 4. Create and Configure Environment Variables
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash
SECRET_KEY=generate_a_random_secret_key
```
*Note: If no `GEMINI_API_KEY` is provided, the application defaults to Demo Mode.*

### 5. Install Dependencies
```bash
pip install -r requirements.txt
```

### 6. Setup Database & Seed Initial Data
Run the database seed script to create all schema tables and pre-populate historical data (6 months of records) for user `alex` (password: `password`):
```bash
python seed_data.py
```

### 7. Run the Application
```bash
python app.py
```

---

##  AI & Forecasting Workflow

```text
      ┌─────────────────────────┐
      │  User Financial Inputs  │
      │(Income/Expenses/Goals)  │
      └────────────┬────────────┘
                   │
                   ▼
      ┌─────────────────────────┐
      │   SQLite DB (Models)    │
      └──────┬────────────┬─────┘
             │            │
             ▼            ▼
      ┌──────────────┐   ┌──────────────┐
      │  ML Engine   │   │  Gemini AI   │
      │ (sklearn LR) │   │    Client    │
      └──────┬───────┘   └──────┬───────┘
             │                  │
             ▼                  ▼
      ┌──────────────┐   ┌──────────────┐
      │  Next Month  │   │ Personalized │
      │   Forecast   │   │ Advisory/Chat│
      └──────┬───────┘   └──────┬───────┘
             │                  │
             └──────────┬───────┘
                        │
                        ▼
      ┌─────────────────────────┐
      │  Interactive Dashboard  │
      └─────────────────────────┘
```

---

##  Requirements

* Python 3.10+
* Flask
* Flask-SQLAlchemy
* Flask-Login
* Scikit-learn
* Pandas
* Numpy
* Google-GenAI
* Python-dotenv
