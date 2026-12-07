"""Validation and cleaning of user input. Raises ValidationError with per-field messages."""
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from app.exceptions import ValidationError
from app.utils import current_month

PAYMENT_METHODS = ("Cash", "Card", "UPI", "Net Banking")
MAX_AMOUNT = Decimal("10000000")   # ₹1 crore


def parse_amount(raw):
    """'1,234.5' -> 123450 (paise). Raises ValueError with a friendly message."""
    try:
        value = Decimal(str(raw).strip().replace(",", ""))
    except InvalidOperation:
        raise ValueError("Enter a valid number, e.g. 250 or 99.50.")
    if not value.is_finite():
        raise ValueError("Enter a valid number, e.g. 250 or 99.50.")
    if value <= 0:
        raise ValueError("Amount must be greater than zero.")
    if value > MAX_AMOUNT:
        raise ValueError("Amount is too large (maximum ₹1,00,00,000).")
    return int((value * 100).to_integral_value(rounding=ROUND_HALF_UP))


def parse_date(raw):
    try:
        parsed = datetime.strptime(str(raw).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Use a valid date (YYYY-MM-DD).")
    if parsed.year < 2000:
        raise ValueError("Date is too far in the past.")
    if parsed > date.today():
        raise ValueError("Date cannot be in the future.")
    return parsed.isoformat()


def validate_expense(form, valid_category_ids):
    """Return a clean dict ready for the database, or raise ValidationError."""
    errors, clean = {}, {}

    try:
        clean["amount_paise"] = parse_amount(form.get("amount", ""))
    except ValueError as err:
        errors["amount"] = str(err)

    try:
        category_id = int(form.get("category_id", ""))
        if category_id not in valid_category_ids:
            raise ValueError
        clean["category_id"] = category_id
    except ValueError:
        errors["category_id"] = "Choose a category."

    description = str(form.get("description", "")).strip()
    if not 1 <= len(description) <= 100:
        errors["description"] = "Description must be 1-100 characters."
    else:
        clean["description"] = description

    try:
        clean["expense_date"] = parse_date(form.get("expense_date", ""))
    except ValueError as err:
        errors["expense_date"] = str(err)

    method = form.get("payment_method", "")
    if method not in PAYMENT_METHODS:
        errors["payment_method"] = "Choose a payment method."
    else:
        clean["payment_method"] = method

    if errors:
        raise ValidationError(errors)
    return clean


def parse_month(raw, default=None):
    """Return 'YYYY-MM'. Falls back to default/current month on bad input."""
    fallback = default or current_month()
    if not raw:
        return fallback
    try:
        datetime.strptime(str(raw), "%Y-%m")
        return str(raw)
    except ValueError:
        return fallback


def optional_month(raw):
    """Return raw if it is a valid 'YYYY-MM', otherwise '' (meaning: all months)."""
    if raw:
        try:
            datetime.strptime(str(raw), "%Y-%m")
            return str(raw)
        except ValueError:
            pass
    return ""
