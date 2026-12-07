import re
import unittest

from tests.base import AppTestCase
from app import repository as repo


class TestPages(AppTestCase):
    def test_pages_load(self):
        for path in ("/", "/expenses", "/expenses/new", "/budgets", "/export.csv"):
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_health(self):
        self.assertEqual(self.client.get("/health").get_json(), {"status": "ok"})

    def test_404_page(self):
        res = self.client.get("/does-not-exist")
        self.assertEqual(res.status_code, 404)
        self.assertIn(b"Back to dashboard", res.data)

    def test_missing_expense_is_404(self):
        self.assertEqual(self.client.get("/expenses/999/edit").status_code, 404)
        self.assertEqual(self.client.post("/expenses/999/delete").status_code, 404)

    def test_security_headers(self):
        res = self.client.get("/")
        self.assertEqual(res.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(res.headers["X-Frame-Options"], "DENY")


class TestExpenseFlow(AppTestCase):
    def test_create_edit_delete(self):
        res = self.client.post("/expenses/new", data=self.form(), follow_redirects=True)
        self.assertIn(b"Expense added", res.data)
        eid = repo.search_expenses()[0]["id"]

        res = self.client.post(f"/expenses/{eid}/edit", data=self.form(description="Biryani"), follow_redirects=True)
        self.assertIn(b"Biryani", res.data)

        res = self.client.post(f"/expenses/{eid}/delete", follow_redirects=True)
        self.assertIn(b"Expense deleted", res.data)
        self.assertEqual(repo.count_expenses(), 0)

    def test_validation_errors_shown(self):
        res = self.client.post("/expenses/new", data=self.form(amount="abc", description=""))
        self.assertEqual(res.status_code, 422)
        self.assertIn(b"Enter a valid number", res.data)
        self.assertEqual(repo.count_expenses(), 0)

    def test_input_is_escaped(self):
        self.client.post("/expenses/new", data=self.form(description="<script>alert(1)</script>"))
        page = self.client.get("/expenses").data
        self.assertNotIn(b"<script>alert(1)</script>", page)
        self.assertIn(b"&lt;script&gt;", page)

    def test_filters_and_export(self):
        self.client.post("/expenses/new", data=self.form(description="Pizza"))
        self.client.post("/expenses/new", data=self.form(description="Metro",
                         category_id=str(self.category_id("Transport"))))
        self.assertEqual(self.client.get("/expenses?q=pizza").data.count(b"<tr>\n        <td>"), 1)
        res = self.client.get("/export.csv?q=metro")
        self.assertEqual(res.mimetype, "text/csv")
        self.assertIn(b"Metro", res.data)
        self.assertNotIn(b"Pizza", res.data)

    def test_budgets_page(self):
        cid = self.category_id()
        res = self.client.post("/budgets", data={f"budget_{cid}": "4000"}, follow_redirects=True)
        self.assertIn(b"Budgets saved", res.data)
        self.assertIn(b'value="4000"', res.data)
        bad = self.client.post("/budgets", data={f"budget_{cid}": "oops"})
        self.assertEqual(bad.status_code, 422)

    def test_demo_reset_disabled_by_default(self):
        self.assertEqual(self.client.post("/demo/reset").status_code, 404)


class TestCsrf(AppTestCase):
    csrf = True

    def test_post_without_token_rejected(self):
        res = self.client.post("/expenses/new", data=self.form())
        self.assertEqual(res.status_code, 400)
        self.assertEqual(repo.count_expenses(), 0)

    def test_post_with_token_accepted(self):
        page = self.client.get("/expenses/new").get_data(as_text=True)
        token = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
        res = self.client.post("/expenses/new", data={**self.form(), "csrf_token": token})
        self.assertEqual(res.status_code, 302)
        self.assertEqual(repo.count_expenses(), 1)


class TestUnexpectedError(AppTestCase):
    def test_500_page_has_no_traceback(self):
        self.app.config["PROPAGATE_EXCEPTIONS"] = False
        self.app.testing = False

        @self.app.get("/boom")
        def boom():
            raise RuntimeError("secret internal detail")

        res = self.client.get("/boom")
        self.assertEqual(res.status_code, 500)
        self.assertNotIn(b"secret internal detail", res.data)
        self.assertIn(b"Unexpected server error", res.data)


if __name__ == "__main__":
    unittest.main()
