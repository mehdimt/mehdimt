import unittest
import numpy as np
from retrieval_analysis import precision_rows,paired_summary

class RetrievalAnalysisTests(unittest.TestCase):
    def test_perfect_and_paired(self):
        x=np.eye(2)
        p=precision_rows(x,np.array([0,1]),x,np.array([0,1]),1)
        self.assertTrue(np.array_equal(p,[1,1]))
        r=paired_summary(np.zeros(2),p,np.array([0,1]),20)
        self.assertEqual(r["bootstrap_95_percentile"],[1,1])
        self.assertEqual(r["mean_difference"],1)
        self.assertEqual(sum(v["queries"] for v in r["per_class"].values()),2)
