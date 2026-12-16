from datetime import datetime
import unittest
from retail_benchmark import analyze


def row(invoice="1",q=1,p="1.25",month=1,customer=1):
    return (invoice,"sku","item",q,datetime(2011,month,1),p,customer,"UK")


class RetailTests(unittest.TestCase):
    def test_decimal_returns(self):
        r=analyze([row(q=3,p="0.1"),row("C2",q=-1,p="0.1")])
        self.assertEqual(r["monthly"][0]["net_sales_gbp"],"0.2")
        self.assertIsNone(r["gross_profit"])

    def test_missing_customer_retained(self):
        r=analyze([row(customer=None)])
        self.assertEqual(r["monthly"][0]["gross_sales_gbp"],"1.25")
        self.assertEqual(r["known_purchasing_customers"],0)

    def test_cohorts(self):
        r=analyze([row(),row("2",month=2),row("3",customer=2)])
        self.assertEqual(r["cohorts"][0]["active_by_month_offset"],{"0":1.0,"1":0.5})
        self.assertEqual(r["repeat_month_customers"],1)

    def test_bad_rows(self):
        r=analyze([row(q="nan"),row(p=-1),row("C2",q=1)])
        self.assertEqual(r["data_quality"]["excluded_invalid"],2)
        self.assertEqual(r["data_quality"]["excluded_positive_cancellation"],1)
        self.assertEqual(r["monthly"],[])

    def test_segments_reconcile(self):
        r=analyze([row(),row("2",month=2),row("3",customer=2,month=2),row("4",customer=3,month=8)])
        self.assertEqual(sum(x["customers"] for x in r["customer_segments"]),3)
        self.assertEqual(r["segment_reference_date"],"2011-08-01")
