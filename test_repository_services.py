import unittest
from datetime import date

from tests.base import AppTestCase
from app import repository as repo
from app import services
from app.exceptions import NotFoundError, ValidationError


class TestRepository(AppTestCase):
    def test_crud(self):
        eid = repo.add_expense(self.expense_data())
        self.assertEqual(repo.get_expense(eid)["description"], "Lunch")
        repo.update_expense(eid, self.expense_data(description="Dinner", amount_paise=30000))
        row = repo.get_expense(eid)
        self.assertEqual((row["description"], row["amount_paise"]), ("Dinner", 30000))
        repo.delete_expense(eid)
        with self.assertRaises(NotFoundError):
            repo.get_expense(eid)

    def test_missing_raises(self):
        with self.assertRaises(NotFoundError):
            repo.update_expense(999, self.expense_data())
        with self.assertRaises(NotFoundError):
            repo.delete_expense(999)

    def test_search_filters(self):
        repo.add_expense(self.expense_data(description="Pizza", expense_date="2026-11-05"))
        repo.add_expense(self.expense_data(description="Metro", expense_date="2026-12-05",
                                           category_id=self.category_id("Transport")))
        self.assertEqual(len(repo.search_expenses()), 2)
        self.assertEqual(len(repo.search_expenses(month="2026-12")), 1)
        self.assertEqual(len(repo.search_expenses(category_id=self.category_id("Food"))), 1)
        self.assertEqual(len(repo.search_expenses(query="piz")), 1)

    def test_sql_injection_is_harmless(self):
        repo.add_expense(self.expense_data())
        self.assertEqual(len(repo.search_expenses(query="' OR 1=1 --")), 0)
        self.assertEqual(repo.count_expenses(), 1)

    def test_aggregates(self):
        repo.add_expense(self.expense_data(amount_paise=10000, expense_date="2026-12-01"))
        repo.add_expense(self.expense_data(amount_paise=5000, expense_date="2026-12-02",
                                           category_id=self.category_id("Bills")))
        repo.add_expense(self.expense_data(amount_paise=7000, expense_date="2026-11-02"))
        self.assertEqual(repo.month_total("2026-12"), 15000)
        totals = repo.category_totals("2026-12")
        self.assertEqual([t["name"] for t in totals], ["Food", "Bills"])
        self.assertEqual(repo.monthly_totals(["2026-11", "2026-12"]), {"2026-11": 7000, "2026-12": 15000})

    def test_budgets_upsert_and_remove(self):
        cid = self.category_id()
        repo.set_budget(cid, 500000)
        repo.set_budget(cid, 600000)
        self.assertEqual([b["monthly_limit_paise"] for b in repo.list_budgets()], [600000])
        repo.remove_budget(cid)
        self.assertEqual(repo.list_budgets(), [])


class TestServices(AppTestCase):
    def test_budget_state(self):
        self.assertEqual(services.budget_state(50, 100), (50, "ok"))
        self.assertEqual(services.budget_state(85, 100), (85, "warn"))
        self.assertEqual(services.budget_state(150, 100), (150, "over"))
        self.assertEqual(services.budget_state(10, 0), (0, "none"))

    def test_dashboard(self):
        cid = self.category_id()
        repo.add_expense(self.expense_data(amount_paise=90000, expense_date="2026-12-01"))
        repo.set_budget(cid, 100000)
        d = services.dashboard("2026-12")
        self.assertEqual((d["total"], d["transactions"], d["top_category"]), (90000, 1, "Food"))
        self.assertEqual(d["budgets"][0]["status"], "warn")
        self.assertEqual(len(d["trend"]), 6)

    def test_empty_dashboard(self):
        d = services.dashboard("2026-12")
        self.assertEqual((d["total"], d["top_category"], d["breakdown"]), (0, None, []))

    def test_save_budgets(self):
        cats = repo.list_categories()
        form = {f"budget_{cats[0]['id']}": "5,000", f"budget_{cats[1]['id']}": ""}
        services.save_budgets(form, cats)
        self.assertEqual(repo.list_budgets()[0]["monthly_limit_paise"], 500000)
        with self.assertRaises(ValidationError):
            services.save_budgets({f"budget_{cats[0]['id']}": "abc"}, cats)

    def test_csv_export(self):
        repo.add_expense(self.expense_data(description='Dosa, "special"'))
        text = services.export_csv(repo.search_expenses())
        self.assertIn("Date,Category,Description,Amount (INR),Payment method", text)
        self.assertIn('"Dosa, ""special"""', text)
        self.assertIn("250.00", text)

    def test_seed_and_reset(self):
        self.assertEqual(services.seed_demo(today=date(2026, 12, 6)), 60)
        self.assertEqual(repo.count_expenses(), 60)
        self.assertGreater(len(repo.list_budgets()), 0)
        services.reset_demo()
        self.assertEqual(repo.count_expenses(), 60)


if __name__ == "__main__":
    unittest.main()
