import unittest
from datetime import date

import pandas as pd

from expenses import OUT, categorise, parse_date, run


class ExpenseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run()
        cls.rows = pd.read_csv(OUT / "expenses.csv").set_index("txn_id")

    def test_categories(self):
        self.assertEqual(categorise("", "Metro recharge"), ("Transport", "RULE"))
        self.assertEqual(categorise("", "Unknown merchant"), ("Uncategorised", "DEFAULT"))
        self.assertEqual(self.rows.loc["TXN00046", "category_name"], "Uncategorised")

    def test_refund(self):
        refund = self.rows.loc["TXN00593"]
        self.assertEqual(refund.signed_amount, -1299)
        self.assertEqual(refund.month, "2025-06")

    def test_month_end(self):
        self.assertEqual(parse_date("2025-02-28 23:59:59"), date(2025, 2, 28))
        self.assertEqual(parse_date("01/03/2025"), date(2025, 3, 1))
        self.assertIsNone(parse_date("31/02/2025"))

    def test_sample_totals(self):
        self.assertTrue(self.rows.index.is_unique)
        self.assertEqual(len(self.rows), 596)
        self.assertAlmostEqual(self.rows.signed_amount.sum(), 291758.53)
        report = pd.read_csv(OUT / "monthly.csv")
        self.assertEqual(len(report), 12)
        self.assertTrue(report.difference.eq(0).all())
