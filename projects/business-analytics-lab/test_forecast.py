import unittest
from forecast import forecast

class ForecastTests(unittest.TestCase):
    def test_rolling_origin(self):
        rows=[{"month":f"2020-{i:02}","net_sales_gbp":str(i*10)} for i in range(1,9)]
        r=forecast(rows)
        self.assertEqual(r["evaluated_months"],3)
        self.assertEqual(r["folds"][0]["month"],"2020-05")
        self.assertEqual(r["folds"][0]["last_month_gbp"],"40")
        self.assertEqual(r["folds"][0]["rolling_mean_3_gbp"],"30")
        self.assertEqual(r["methods"]["last_month"]["mae_gbp"],"10.00")
        self.assertEqual(r["excluded_boundary_months"],["2020-01","2020-08"])

    def test_insufficient(self):
        self.assertEqual(forecast([])["status"],"insufficient complete months")
