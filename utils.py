"""Small helpers: money formatting and month arithmetic."""
import calendar
from datetime import date


def format_inr(paise):
    """12345678 paise -> '₹1,23,456.78' (Indian digit grouping)."""
    paise = int(paise or 0)
    sign = "-" if paise < 0 else ""
    rupees, minor = divmod(abs(paise), 100)
    digits = str(rupees)
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        digits = ",".join(groups + [tail])
    return f"{sign}₹{digits}.{minor:02d}"


def current_month(today=None):
    today = today or date.today()
    return f"{today.year:04d}-{today.month:02d}"


def shift_month(month, delta):
    """'2026-12' shifted by +1 -> '2027-01'."""
    year, mon = int(month[:4]), int(month[5:7])
    index = year * 12 + (mon - 1) + delta
    return f"{index // 12:04d}-{index % 12 + 1:02d}"


def recent_months(end_month, count=6):
    """Oldest -> newest list of `count` months ending at end_month."""
    return [shift_month(end_month, -i) for i in range(count - 1, -1, -1)]


def month_label(month):
    return f"{calendar.month_abbr[int(month[5:7])]} {month[:4]}"


def days_elapsed(month, today=None):
    """Days used for 'average per day': full month, or day-of-month if it is the current month."""
    today = today or date.today()
    year, mon = int(month[:4]), int(month[5:7])
    total = calendar.monthrange(year, mon)[1]
    if (year, mon) == (today.year, today.month):
        return max(today.day, 1)
    return total
