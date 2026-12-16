import unittest
from cohort_export import rows

class CohortTests(unittest.TestCase):
    def test_observed_only_and_zero(self):
        report={"monthly":[{"month":"2011-01"},{"month":"2011-02"},{"month":"2011-03"}],
                "cohorts":[{"first_observed_month":"2011-02","customers":2,"active_by_month_offset":{"0":1}}]}
        result=list(rows(report))
        self.assertEqual(len(result),2)
        self.assertEqual(result[1]["observed_active_share"],"0")
        self.assertTrue(result[1]["boundary_month"])
