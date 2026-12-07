import unittest
from datetime import date, timedelta

from tests.base import AppTestCase  # noqa: F401  (sets sys.path)
from app.exceptions import ValidationError
from app.utils import days_elapsed, format_inr, month_label, recent_months, shift_month
from app.validators import (optional_month, parse_amount, parse_date, parse_month,
                            validate_expense)


class TestUtils(unittest.TestCase):
    def test_format_inr(self):
        self.assertEqual(format_inr(0), "₹0.00")
        self.assertEqual(format_inr(99050), "₹990.50")
        self.assertEqual(format_inr(12345678), "₹1,23,456.78")
        self.assertEqual(format_inr(-5000), "-₹50.00")

    def test_months(self):
        self.assertEqual(shift_month("2026-12", 1), "2027-01")
        self.assertEqual(shift_month("2026-01", -1), "2025-12")
        self.assertEqual(recent_months("2026-02", 3), ["2025-12", "2026-01", "2026-02"])
        self.assertEqual(month_label("2026-12"), "Dec 2026")

    def test_days_elapsed(self):
        self.assertEqual(days_elapsed("2026-02", today=date(2026, 12, 6)), 28)
        self.assertEqual(days_elapsed("2026-12", today=date(2026, 12, 6)), 6)


class TestValidators(unittest.TestCase):
    def test_amount_ok(self):
        self.assertEqual(parse_amount("250"), 25000)
        self.assertEqual(parse_amount("1,234.5"), 123450)
        self.assertEqual(parse_amount("0.005"), 1)

    def test_amount_bad(self):
        for bad in ("abc", "", "-5", "0", "NaN", "Infinity", "1e309", "99999999"):
            with self.assertRaises(ValueError, msg=bad):
                parse_amount(bad)

    def test_date(self):
        self.assertEqual(parse_date("2026-01-15"), "2026-01-15")
        for bad in ("15-01-2026", "2026-13-01", "1999-01-01", (date.today() + timedelta(days=2)).isoformat()):
            with self.assertRaises(ValueError, msg=bad):
                parse_date(bad)

    def test_month_helpers(self):
        self.assertEqual(parse_month("2026-05"), "2026-05")
        self.assertRegex(parse_month("garbage"), r"^\d{4}-\d{2}$")
        self.assertEqual(optional_month("2026-05"), "2026-05")
        self.assertEqual(optional_month("x"), "")

    def test_validate_expense(self):
        good = {"amount": "10", "category_id": "1", "description": " Tea ",
                "expense_date": "2026-12-01", "payment_method": "Cash"}
        clean = validate_expense(good, {1, 2})
        self.assertEqual((clean["amount_paise"], clean["description"]), (1000, "Tea"))
        with self.assertRaises(ValidationError) as ctx:
            validate_expense({"amount": "x", "category_id": "9", "description": "",
                              "expense_date": "no", "payment_method": "Gold"}, {1, 2})
        self.assertEqual(set(ctx.exception.errors), {"amount", "category_id", "description",
                                                     "expense_date", "payment_method"})


if __name__ == "__main__":
    unittest.main()
