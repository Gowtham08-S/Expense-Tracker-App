# 💸 Expense Tracker

A portfolio-ready web application to record expenses, set monthly budgets and understand spending. Built with **Python, Flask and SQLite** as my Python Capstone Project.

| | |
|---|---|
| 🌐 **Live website** | https://gowtham08-s.github.io/expense-tracker/ |
| 🎥 **Demo video** | <PASTE YOUR VIDEO LINK HERE> |
| 💻 **Source code** | https://github.com/Gowtham08-S/expense-tracker |

![Dashboard](docs/screenshots/dashboard.png)

## Features
- **Full CRUD:** add, view, edit and delete expenses
- **Dashboard:** total spent, transactions, average per day, top category, spending by category, 6-month trend
- **Budgets:** monthly limit per category with status (green < 80%, orange >= 80%, red = over budget)
- **Search and filter** by month, category and description; **export to CSV**
- **Validation** with clear messages under each field
- **Exception safety:** typed exceptions, friendly error pages, no stack traces shown to users
- **Logging** to console and rotating file `logs/app.log`
- **Security:** parameterised SQL, CSRF tokens, auto-escaped templates, security headers
- **34 automated tests**; responsive design with dark-mode support

## Screenshots
| Expenses | Add expense | Budgets |
|---|---|---|
| ![Expenses](docs/screenshots/expenses.png) | ![Add](docs/screenshots/add-expense.png) | ![Budgets](docs/screenshots/budgets.png) |

## Tech Stack
Python 3.12 · Flask · SQLite (`sqlite3`) · Jinja2 · HTML/CSS · unittest · Gunicorn (deployment)

## System Architecture
Layered design: **routes → services → repository → SQLite**. Full diagrams and explanation: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

```mermaid
flowchart LR
    B[Browser] --> R[routes.py] --> S[services.py] --> P[repository.py] --> D[(SQLite)]
    R --> V[validators.py]
    R --> T[Templates + CSS]
```

## Database Schema
Three tables. Money is stored as **integer paise** (no floating-point errors).

```mermaid
erDiagram
    CATEGORIES ||--o{ EXPENSES : has
    CATEGORIES ||--o| BUDGETS : has
    CATEGORIES { int id PK
                 text name UK }
    EXPENSES { int id PK
               int amount_paise
               int category_id FK
               text description
               text expense_date
               text payment_method
               text created_at
               text updated_at }
    BUDGETS { int id PK
              int category_id FK
              int monthly_limit_paise }
```

```sql
CREATE TABLE categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);

CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
    category_id INTEGER NOT NULL REFERENCES categories(id),
    description TEXT NOT NULL,
    expense_date TEXT NOT NULL,                    -- YYYY-MM-DD
    payment_method TEXT NOT NULL DEFAULT 'UPI'
        CHECK (payment_method IN ('Cash','Card','UPI','Net Banking')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL UNIQUE REFERENCES categories(id) ON DELETE CASCADE,
    monthly_limit_paise INTEGER NOT NULL CHECK (monthly_limit_paise > 0)
);
```
Full schema file: [`app/schema.sql`](app/schema.sql)

## Project Structure
```
expense-tracker/
├── run.py                  # start the dev server
├── app/
│   ├── __init__.py         # application factory, error handlers
│   ├── routes.py           # URLs, CSRF, rendering
│   ├── services.py         # business logic
│   ├── repository.py       # all SQL (CRUD + reports)
│   ├── validators.py       # input validation
│   ├── db.py, schema.sql   # database setup
│   ├── exceptions.py       # custom exceptions
│   ├── logging_config.py   # logging setup
│   ├── utils.py            # money + month helpers
│   ├── templates/          # Jinja2 pages
│   └── static/style.css
├── tests/                  # 34 unit and route tests
├── docs/                   # index.html (live website), architecture, deployment, demo script, screenshots
├── logs/                   # app.log is created here
├── requirements.txt · Procfile · render.yaml
```

## Setup and Run
```bash
git clone https://github.com/Gowtham08-S/expense-tracker.git
cd expense-tracker

python -m venv venv
venv\Scripts\activate          # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt

python run.py
```
Open **http://127.0.0.1:5000**. On first run the database is created and filled with sample data.

## Run Tests
```bash
python -m unittest discover tests
```

## Configuration (environment variables)
| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | signs sessions and CSRF tokens | dev key (a warning is logged; set your own in production) |
| `SEED_DEMO` | `1` loads sample data when the database is empty | `1` |
| `DEMO_MODE` | `1` shows a "Reset demo data" button (for public demos) | `0` |

## Logging and Error Handling
- Every create / update / delete, validation problem, security failure and unexpected error is logged with a timestamp to `logs/app.log` (rotating, 3 backups).
- Expected problems (`ValidationError`, `NotFoundError`) become clear messages or friendly pages.
- Unexpected errors are logged with a full traceback, and the user sees a generic 500 page.

## Live Website and Deployment
- **Live demo site (GitHub Pages):** [`docs/index.html`](docs/index.html) is a self-contained website with an interactive JavaScript version of the tracker, plus the architecture and database documentation. Data stays in the visitor's browser.
- **Full Flask + SQLite app:** runs locally (above) or on Render using `render.yaml` / `Procfile`.
- Step-by-step guide for both: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- Note: on free Flask hosting SQLite data is temporary; sample data reloads automatically.

## Future Improvements
User accounts and login, recurring expenses, charts with Chart.js, PostgreSQL, Docker, REST API.

## Author
**YOUR NAME** · [LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/Gowtham08-S)
