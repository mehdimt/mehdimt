import unittest
from reconcile import reconcile

class ReconciliationTests(unittest.TestCase):
    def fixture(self):
        return {"monthly":[{"gross_sales_gbp":"0.3","returns_gbp":"0.1","net_sales_gbp":"0.2"}],
                "data_quality":{"input_rows":3,"accepted_rows":2,"excluded_invalid":1,"sale_rows":1,"return_rows":1}}
    def test_exact_decimal(self):
        self.assertEqual(reconcile(self.fixture())["net_sales_gbp"],"0.2")
    def test_reject_bad_totals(self):
        r=self.fixture()
        r["monthly"][0]["net_sales_gbp"]="0.3"
        with self.assertRaises(ValueError):
            reconcile(r)
    def test_reject_bad_counts(self):
        r=self.fixture()
        r["data_quality"]["input_rows"]=4
        with self.assertRaises(ValueError):
            reconcile(r)
