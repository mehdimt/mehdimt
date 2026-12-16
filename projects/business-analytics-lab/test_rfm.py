from datetime import datetime
from decimal import Decimal
import unittest
from rfm import summarize

class RFMTests(unittest.TestCase):
    def test_group_reconciliation(self):
        d=datetime(2011,12,1)
        data={"a":{"last":d,"invoices":{"1"},"gross":Decimal("99.99")},
              "b":{"last":datetime(2011,8,1),"invoices":{"2","3"},"gross":Decimal("1000")}}
        r=summarize(data,d)
        self.assertEqual(sum(b["customers"] for b in r["bands"]),2)
        self.assertEqual(r["known_customer_gross_sales_gbp"],"1099.99")
        self.assertEqual(r["bands"][0]["recency_days"],"0–30")
        self.assertNotIn("customer_id",str(r))
