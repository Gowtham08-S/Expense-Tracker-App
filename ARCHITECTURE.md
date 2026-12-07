# System Architecture

The app follows a **layered architecture**. Each layer has one job and only talks to the layer below it.

```mermaid
flowchart TD
    B[Browser] -->|HTTP| R[routes.py<br/>HTTP + CSRF + templates]
    R --> V[validators.py<br/>clean and validate input]
    R --> S[services.py<br/>business logic]
    S --> P[repository.py<br/>all SQL queries]
    R --> P
    P --> D[(SQLite<br/>expenses.db)]
    R --> T[Jinja templates<br/>+ CSS]
    E[exceptions.py] -. used by all layers .- R
    L[logging_config.py<br/>console + logs/app.log] -. used by all layers .- S
```

## Module responsibilities

| Module | Responsibility |
|---|---|
| `app/__init__.py` | Application factory, config, error handlers, security headers |
| `app/routes.py` | URL routes, CSRF check, calls services, renders pages (kept thin) |
| `app/services.py` | Business logic: dashboard numbers, budget status, CSV export, demo data |
| `app/repository.py` | **Only place with SQL.** Parameterised queries, converts DB errors to `AppError` |
| `app/validators.py` | Cleans and validates input (amount, date, category...) |
| `app/db.py` + `schema.sql` | Connection per request and table definitions |
| `app/exceptions.py` | `AppError`, `ValidationError`, `NotFoundError` |
| `app/logging_config.py` | Rotating file log + console log |
| `app/utils.py` | Money formatting (Indian grouping), month arithmetic |
| `app/templates/`, `app/static/` | HTML (Jinja2, auto-escaped) and CSS |

## Request flow (adding an expense)
1. Browser submits the form (`POST /expenses/new`) with a CSRF token.
2. `routes.py` checks the CSRF token, then calls `validate_expense()`.
3. Invalid input raises `ValidationError`; the form is shown again with a message under each bad field (HTTP 422).
4. Valid input goes to `repository.add_expense()`, which runs a parameterised `INSERT` and logs the action.
5. The user is redirected to the expense list with a success message.

## Database design

```mermaid
erDiagram
    CATEGORIES ||--o{ EXPENSES : "has"
    CATEGORIES ||--o| BUDGETS  : "has (max one)"
    CATEGORIES {
        int id PK
        text name UK
    }
    EXPENSES {
        int id PK
        int amount_paise "CHECK > 0"
        int category_id FK
        text description
        text expense_date "YYYY-MM-DD"
        text payment_method "Cash/Card/UPI/Net Banking"
        text created_at
        text updated_at
    }
    BUDGETS {
        int id PK
        int category_id FK,UK
        int monthly_limit_paise "CHECK > 0"
    }
```

### Table: `categories`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| name | TEXT | NOT NULL, UNIQUE |

### Table: `expenses`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| amount_paise | INTEGER | NOT NULL, CHECK (> 0) |
| category_id | INTEGER | NOT NULL, FOREIGN KEY -> categories(id) |
| description | TEXT | NOT NULL |
| expense_date | TEXT | NOT NULL, format `YYYY-MM-DD` |
| payment_method | TEXT | NOT NULL, CHECK in (`Cash`, `Card`, `UPI`, `Net Banking`) |
| created_at / updated_at | TEXT | NOT NULL, default `CURRENT_TIMESTAMP` |

Indexes: `idx_expenses_date`, `idx_expenses_category`.

### Table: `budgets`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| category_id | INTEGER | NOT NULL, UNIQUE, FOREIGN KEY -> categories(id) ON DELETE CASCADE |
| monthly_limit_paise | INTEGER | NOT NULL, CHECK (> 0) |

## Key design decisions
- **Money is stored as integer paise**, never floats, so there are no rounding errors (`0.1 + 0.2` problems). `Decimal` is used while parsing input.
- **Repository pattern:** all SQL is in one file, so the rest of the app never touches the database directly and is easy to test.
- **Parameterised SQL everywhere** to prevent SQL injection (a test proves `' OR 1=1 --` returns nothing).
- **Exception safety:** expected problems raise typed exceptions that become friendly pages; unexpected ones are logged with a traceback and the user sees a generic 500 page, never a stack trace.
- **CSRF protection** on every POST using a per-session token; Jinja2 auto-escapes output (XSS test included).
- **Logging:** every create/update/delete, validation or security problem and unexpected error is logged to `logs/app.log` (rotating, 500 KB x 3 files).
- **Application factory** (`create_app`) so tests build a fresh app with a temporary database.
