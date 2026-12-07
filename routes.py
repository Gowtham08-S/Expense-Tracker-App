"""HTTP routes (thin: validate -> call service/repository -> render)."""
import hmac
import logging
import secrets
from datetime import date

from flask import (Blueprint, Response, abort, current_app, flash, jsonify,
                   redirect, render_template, request, session, url_for)

from app import repository as repo
from app import services
from app.exceptions import ValidationError
from app.validators import PAYMENT_METHODS, optional_month, parse_month, validate_expense

logger = logging.getLogger(__name__)
bp = Blueprint("main", __name__)


# ---------- CSRF protection for every POST ----------
def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


@bp.before_request
def csrf_protect():
    if request.method == "POST" and current_app.config["CSRF_ENABLED"]:
        sent = request.form.get("csrf_token", "").encode()
        expected = session.get("_csrf", "").encode()
        if not expected or not hmac.compare_digest(sent, expected):
            logger.warning("CSRF check failed for %s", request.path)
            abort(400, "Security check failed. Please reload the page and try again.")


def _filters():
    """Read list filters from the query string."""
    try:
        category_id = int(request.args.get("category", ""))
    except ValueError:
        category_id = None
    return {"month": optional_month(request.args.get("month", "")),
            "category_id": category_id,
            "query": request.args.get("q", "").strip()[:50]}


def _form_context(**extra):
    return {"categories": repo.list_categories(), "methods": PAYMENT_METHODS, **extra}


# ---------- pages ----------
@bp.get("/")
def dashboard():
    month = parse_month(request.args.get("month"))
    return render_template("index.html", d=services.dashboard(month))


@bp.get("/expenses")
def expenses():
    f = _filters()
    rows = repo.search_expenses(**f)
    return render_template("expenses.html", rows=rows, f=f, categories=repo.list_categories(),
                           total=sum(r["amount_paise"] for r in rows))


@bp.route("/expenses/new", methods=["GET", "POST"])
def new_expense():
    values, errors = {"expense_date": date.today().isoformat(), "payment_method": "UPI"}, {}
    if request.method == "POST":
        values = request.form.to_dict()
        try:
            clean = validate_expense(request.form, {c["id"] for c in repo.list_categories()})
            repo.add_expense(clean)
            flash("Expense added.", "success")
            return redirect(url_for("main.expenses"))
        except ValidationError as err:
            errors = err.errors
    return render_template("form.html", title="Add expense", values=values, errors=errors,
                           **_form_context()), (422 if errors else 200)


@bp.route("/expenses/<int:expense_id>/edit", methods=["GET", "POST"])
def edit_expense(expense_id):
    expense = repo.get_expense(expense_id)           # 404 page if missing
    values = {"amount": f"{expense['amount_paise'] / 100:.2f}", "category_id": expense["category_id"],
              "description": expense["description"], "expense_date": expense["expense_date"],
              "payment_method": expense["payment_method"]}
    errors = {}
    if request.method == "POST":
        values = request.form.to_dict()
        try:
            clean = validate_expense(request.form, {c["id"] for c in repo.list_categories()})
            repo.update_expense(expense_id, clean)
            flash("Expense updated.", "success")
            return redirect(url_for("main.expenses"))
        except ValidationError as err:
            errors = err.errors
    return render_template("form.html", title="Edit expense", values=values, errors=errors,
                           **_form_context()), (422 if errors else 200)


@bp.post("/expenses/<int:expense_id>/delete")
def delete_expense(expense_id):
    repo.delete_expense(expense_id)
    flash("Expense deleted.", "success")
    return redirect(url_for("main.expenses"))


@bp.route("/budgets", methods=["GET", "POST"])
def budgets():
    categories = repo.list_categories()
    errors = {}
    if request.method == "POST":
        values = request.form.to_dict()
        try:
            services.save_budgets(request.form, categories)
            flash("Budgets saved.", "success")
            return redirect(url_for("main.budgets"))
        except ValidationError as err:
            errors = err.errors
    else:
        values = {}
        for b in repo.list_budgets():
            p = b["monthly_limit_paise"]
            values[f"budget_{b['category_id']}"] = str(p // 100) if p % 100 == 0 else f"{p / 100:.2f}"
    return render_template("budgets.html", categories=categories, values=values, errors=errors), \
        (422 if errors else 200)


@bp.get("/export.csv")
def export_csv():
    rows = repo.search_expenses(**_filters(), limit=5000)
    return Response(services.export_csv(rows), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=expenses.csv"})


@bp.get("/health")
def health():
    return jsonify({"status": "ok"})


@bp.post("/demo/reset")
def demo_reset():
    if not current_app.config["DEMO_MODE"]:
        abort(404)
    count = services.reset_demo()
    flash(f"Demo data reset ({count} sample expenses).", "success")
    return redirect(url_for("main.dashboard"))
