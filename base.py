import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app import repository as repo


class AppTestCase(unittest.TestCase):
    csrf = False

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({"TESTING": True, "DATABASE": os.path.join(self.tmp, "test.db"),
                               "LOG_TO_FILE": False, "SEED_DEMO": False, "CSRF_ENABLED": self.csrf,
                               "SECRET_KEY": "test"})
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        self.ctx.pop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def category_id(self, name="Food"):
        return next(c["id"] for c in repo.list_categories() if c["name"] == name)

    def expense_data(self, **over):
        data = {"amount_paise": 25000, "category_id": self.category_id(), "description": "Lunch",
                "expense_date": "2026-12-01", "payment_method": "UPI"}
        data.update(over)
        return data

    def form(self, **over):
        data = {"amount": "250", "category_id": str(self.category_id()), "description": "Lunch",
                "expense_date": "2026-12-01", "payment_method": "UPI"}
        data.update(over)
        return data
