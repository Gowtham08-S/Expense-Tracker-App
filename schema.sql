-- Expense Tracker database schema (safe to run repeatedly)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS categories (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS expenses (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    amount_paise   INTEGER NOT NULL CHECK (amount_paise > 0),      -- money stored as integer paise
    category_id    INTEGER NOT NULL REFERENCES categories(id),
    description    TEXT    NOT NULL,
    expense_date   TEXT    NOT NULL,                               -- YYYY-MM-DD
    payment_method TEXT    NOT NULL DEFAULT 'UPI'
                   CHECK (payment_method IN ('Cash', 'Card', 'UPI', 'Net Banking')),
    created_at     TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS budgets (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id         INTEGER NOT NULL UNIQUE REFERENCES categories(id) ON DELETE CASCADE,
    monthly_limit_paise INTEGER NOT NULL CHECK (monthly_limit_paise > 0)
);

CREATE INDEX IF NOT EXISTS idx_expenses_date     ON expenses(expense_date);
CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses(category_id);

INSERT OR IGNORE INTO categories (name) VALUES
    ('Food'), ('Transport'), ('Shopping'), ('Bills'),
    ('Health'), ('Entertainment'), ('Education'), ('Other');
