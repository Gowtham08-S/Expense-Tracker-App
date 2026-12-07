"""Data access layer: ALL SQL lives here. Every query uses bound parameters."""
import logging
import sqlite3

from app.db import get_db
from app.exceptions import AppError, NotFoundError

logger = logging.getLogger(__name__)


def _run(operation):
    """Run a DB operation; convert low-level sqlite errors to AppError after logging."""
    try:
        return operation(get_db())
    except sqlite3.Error as err:
        logger.exception("Database error: %s", err)
        raise AppError("A database error occurred. Please try again.") from err


# ---------- categories ----------
def list_categories():
    return _run(lambda db: db.execute("SELECT id, name FROM categories ORDER BY name").fetchall())


# ---------- expenses (CRUD) ----------
_SELECT = """SELECT e.id, e.amount_paise, e.description, e.expense_date, e.payment_method,
                    e.category_id, c.name AS category
             FROM expenses e JOIN categories c ON c.id = e.category_id"""


def add_expense(data):
    def op(db):
        cur = db.execute(
            "INSERT INTO expenses (amount_paise, category_id, description, expense_date, payment_method) "
            "VALUES (?, ?, ?, ?, ?)",
            (data["amount_paise"], data["category_id"], data["description"],
             data["expense_date"], data["payment_method"]))
        db.commit()
        return cur.lastrowid
    expense_id = _run(op)
    logger.info("Added expense id=%s amount_paise=%s", expense_id, data["amount_paise"])
    return expense_id


def get_expense(expense_id):
    row = _run(lambda db: db.execute(_SELECT + " WHERE e.id = ?", (expense_id,)).fetchone())
    if row is None:
        raise NotFoundError(f"Expense {expense_id} does not exist.")
    return row


def update_expense(expense_id, data):
    get_expense(expense_id)  # raises NotFoundError

    def op(db):
        db.execute(
            "UPDATE expenses SET amount_paise = ?, category_id = ?, description = ?, expense_date = ?, "
            "payment_method = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (data["amount_paise"], data["category_id"], data["description"],
             data["expense_date"], data["payment_method"], expense_id))
        db.commit()
    _run(op)
    logger.info("Updated expense id=%s", expense_id)


def delete_expense(expense_id):
    get_expense(expense_id)

    def op(db):
        db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        db.commit()
    _run(op)
    logger.info("Deleted expense id=%s", expense_id)


def search_expenses(month=None, category_id=None, query=None, limit=500):
    where, params = [], []
    if month:
        where.append("substr(e.expense_date, 1, 7) = ?"); params.append(month)
    if category_id:
        where.append("e.category_id = ?"); params.append(category_id)
    if query:
        where.append("e.description LIKE ?"); params.append(f"%{query}%")
    clause = (" WHERE " + " AND ".join(where)) if where else ""   # only fixed text is joined
    sql = _SELECT + clause + " ORDER BY e.expense_date DESC, e.id DESC LIMIT ?"
    return _run(lambda db: db.execute(sql, params + [limit]).fetchall())


def count_expenses():
    return _run(lambda db: db.execute("SELECT COUNT(*) FROM expenses").fetchone()[0])


def delete_all_expenses_and_budgets():
    def op(db):
        db.execute("DELETE FROM expenses")
        db.execute("DELETE FROM budgets")
        db.commit()
    _run(op)
    logger.warning("All expenses and budgets deleted")


# ---------- aggregates ----------
def month_total(month):
    return _run(lambda db: db.execute(
        "SELECT COALESCE(SUM(amount_paise), 0) FROM expenses WHERE substr(expense_date, 1, 7) = ?",
        (month,)).fetchone()[0])


def category_totals(month):
    return _run(lambda db: db.execute(
        """SELECT c.id AS category_id, c.name, SUM(e.amount_paise) AS total, COUNT(*) AS count
           FROM expenses e JOIN categories c ON c.id = e.category_id
           WHERE substr(e.expense_date, 1, 7) = ?
           GROUP BY c.id ORDER BY total DESC""", (month,)).fetchall())


def monthly_totals(months):
    """Dict month -> total paise for the given list of 'YYYY-MM' strings."""
    placeholders = ",".join("?" * len(months))
    rows = _run(lambda db: db.execute(
        f"SELECT substr(expense_date, 1, 7) AS month, SUM(amount_paise) AS total FROM expenses "
        f"WHERE substr(expense_date, 1, 7) IN ({placeholders}) GROUP BY month", months).fetchall())
    return {r["month"]: r["total"] for r in rows}


# ---------- budgets ----------
def list_budgets():
    return _run(lambda db: db.execute(
        """SELECT b.category_id, c.name, b.monthly_limit_paise
           FROM budgets b JOIN categories c ON c.id = b.category_id ORDER BY c.name""").fetchall())


def set_budget(category_id, limit_paise):
    def op(db):
        db.execute(
            "INSERT INTO budgets (category_id, monthly_limit_paise) VALUES (?, ?) "
            "ON CONFLICT(category_id) DO UPDATE SET monthly_limit_paise = excluded.monthly_limit_paise",
            (category_id, limit_paise))
        db.commit()
    _run(op)


def remove_budget(category_id):
    def op(db):
        db.execute("DELETE FROM budgets WHERE category_id = ?", (category_id,))
        db.commit()
    _run(op)
