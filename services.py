"""Business logic: dashboard numbers, budgets, demo data, CSV export."""
import csv
import io
import logging
import random
from datetime import date, timedelta

from app import repository as repo
from app.exceptions import ValidationError
from app.utils import current_month, days_elapsed, month_label, recent_months
from app.validators import parse_amount

logger = logging.getLogger(__name__)


def budget_state(spent, limit):
    """Return (percent, status) where status is ok / warn (>=80%) / over (>100%)."""
    if not limit:
        return 0, "none"
    percent = round(spent * 100 / limit)
    if spent > limit:
        return percent, "over"
    return percent, "warn" if percent >= 80 else "ok"


def dashboard(month):
    total = repo.month_total(month)
    categories = repo.category_totals(month)
    spent_by_cat = {c["category_id"]: c["total"] for c in categories}
    biggest = max((c["total"] for c in categories), default=0)

    breakdown = [{
        "name": c["name"], "total": c["total"], "count": c["count"],
        "share": round(c["total"] * 100 / total) if total else 0,
        "bar": round(c["total"] * 100 / biggest) if biggest else 0,
    } for c in categories]

    budgets = []
    for b in repo.list_budgets():
        spent = spent_by_cat.get(b["category_id"], 0)
        percent, status = budget_state(spent, b["monthly_limit_paise"])
        budgets.append({"name": b["name"], "spent": spent, "limit": b["monthly_limit_paise"],
                        "percent": percent, "bar": min(percent, 100), "status": status})

    months = recent_months(month, 6)
    totals = repo.monthly_totals(months)
    peak = max(totals.values(), default=0)
    trend = [{"label": month_label(m), "month": m, "total": totals.get(m, 0),
              "height": round(totals.get(m, 0) * 100 / peak) if peak else 0} for m in months]

    return {
        "month": month, "label": month_label(month), "total": total,
        "transactions": sum(c["count"] for c in categories),
        "average_per_day": total // days_elapsed(month),
        "top_category": breakdown[0]["name"] if breakdown else None,
        "breakdown": breakdown, "budgets": budgets, "trend": trend,
        "recent": repo.search_expenses(month=month, limit=5),
    }


def save_budgets(form, categories):
    """Blank input removes a budget; otherwise it must be a valid amount."""
    errors, updates = {}, {}
    for cat in categories:
        raw = str(form.get(f"budget_{cat['id']}", "")).strip()
        if not raw:
            updates[cat["id"]] = None
            continue
        try:
            updates[cat["id"]] = parse_amount(raw)
        except ValueError as err:
            errors[f"budget_{cat['id']}"] = str(err)
    if errors:
        raise ValidationError(errors)
    for category_id, limit in updates.items():
        repo.remove_budget(category_id) if limit is None else repo.set_budget(category_id, limit)
    logger.info("Budgets saved")


def export_csv(expenses):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Date", "Category", "Description", "Amount (INR)", "Payment method"])
    for e in expenses:
        writer.writerow([e["expense_date"], e["category"], e["description"],
                         f"{e['amount_paise'] / 100:.2f}", e["payment_method"]])
    return out.getvalue()


# ---------- demo data ----------
_DEMO = {
    "Food": (["Groceries", "Lunch at cafe", "Dinner with friends", "Swiggy order", "Fruits and vegetables"], 80, 1800),
    "Transport": (["Metro card recharge", "Auto fare", "Petrol", "Cab to airport"], 40, 1500),
    "Shopping": (["New headphones", "T-shirt", "Phone cover", "Books"], 300, 4500),
    "Bills": (["Electricity bill", "Internet bill", "Mobile recharge", "Water bill"], 250, 2500),
    "Health": (["Pharmacy", "Doctor consultation", "Vitamins"], 150, 1800),
    "Entertainment": (["Movie tickets", "OTT subscription", "Gaming"], 150, 1200),
    "Education": (["Online course", "Stationery", "Exam fee"], 200, 3000),
}


def seed_demo(today=None):
    """Insert 60 realistic sample expenses (22 in the current month, the rest over the previous months)."""
    today = today or date.today()
    rng = random.Random(42)
    categories = {c["name"]: c["id"] for c in repo.list_categories()}
    methods = ["UPI", "UPI", "Card", "Cash", "Net Banking"]
    count = 0
    for i in range(60):
        name = rng.choice(list(_DEMO))
        descriptions, low, high = _DEMO[name]
        if i < 22:                                           # this month
            day = today - timedelta(days=rng.randint(0, today.day - 1))
        else:                                                # earlier months
            day = today - timedelta(days=rng.randint(today.day, today.day + 119))
        repo.add_expense({
            "amount_paise": rng.randint(low, high) * 100 + rng.choice([0, 0, 50]),
            "category_id": categories[name], "description": rng.choice(descriptions),
            "expense_date": day.isoformat(), "payment_method": rng.choice(methods)})
        count += 1
    for name, limit in {"Food": 8000, "Transport": 3000, "Shopping": 5000, "Entertainment": 2000}.items():
        repo.set_budget(categories[name], limit * 100)
    logger.info("Seeded %d demo expenses", count)
    return count


def reset_demo():
    repo.delete_all_expenses_and_budgets()
    return seed_demo()
