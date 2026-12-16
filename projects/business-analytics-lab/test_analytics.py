import sqlite3
import unittest
from analytics import connection, report, FIXTURE


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.db = connection()
        self.db.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", FIXTURE)
        self.addCleanup(self.db.close)

    def test_currency_and_completed_scope(self):
        eur, usd = report(self.db, "2026-01", "2026-02")
        self.assertEqual((eur["currency"], usd["currency"]), ("EUR", "USD"))
        self.assertEqual(usd["order_count"], 2)
        self.assertEqual(usd["customers"], 1)
        self.assertEqual(usd["revenue_minor"], 20000)
        self.assertEqual(usd["gross_profit_minor"], 7000)

    def test_unknown_cost_not_zero(self):
        eur = report(self.db, "2026-01", "2026-02")[0]
        self.assertIsNone(eur["gross_profit_minor"])
        self.assertEqual(eur["missing_costs"], 1)

    def test_exclusive_end(self):
        self.assertEqual(report(self.db, "2026-02", "2026-03")[0]["revenue_minor"], 3000)

    def test_empty(self):
        self.assertEqual(report(self.db, "2025-01", "2025-02"), [])

    def test_invalid_period(self):
        for a,b in [("2026-1", "2026-02"), ("2026-13", "2027-01"), ("2026-02", "2026-02")]:
            with self.subTest(a=a,b=b), self.assertRaises(ValueError):
                report(self.db,a,b)

    def test_noninteger_amount_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?)",
                            ("bad","c","2026-01","USD",1.25,0,"completed"))

    def test_negative_adjustment(self):
        self.db.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?)",
                        ("refund","c1","2026-01","USD",-1000,-500,"completed"))
        usd = report(self.db, "2026-01", "2026-02")[1]
        self.assertEqual(usd["revenue_minor"], 19000)
        self.assertEqual(usd["gross_profit_minor"], 6500)

    def test_exact_large_integer(self):
        self.db.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?)",
                        ("large","c","2026-03","USD",9007199254740993,9007199254740992,"completed"))
        self.assertEqual(report(self.db,"2026-03","2026-04")[0]["gross_profit_minor"],1)
