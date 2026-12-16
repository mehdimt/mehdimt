import unittest
import numpy as np
from movielens_benchmark import evaluate, fit, metrics


class MovieLensTests(unittest.TestCase):
    def setUp(self):
        self.genres=np.eye(4,dtype=np.float32)
        self.train=[(0,0,5,0),(1,0,5,0),(1,1,5,0),(2,2,2,0)]

    def test_seen_excludes_negative_ratings(self):
        seen,_=fit(self.train,self.genres,3,4)
        self.assertTrue(seen[2,2])

    def test_perfect_metrics(self):
        self.assertTrue(np.allclose(metrics(np.array([1,2]),{1,2},2),[1,1,1]))

    def test_overlap_rejected(self):
        with self.assertRaises(ValueError):
            evaluate(self.train,[(0,0,5,1)],self.genres,2,3,4)

    def test_six_methods_and_bounds(self):
        r=evaluate(self.train,[(0,1,5,1),(2,3,5,1)],self.genres,2,3,4)
        self.assertEqual(r["evaluated_users"],2)
        self.assertEqual(len(r["methods"]),6)
        for m in r["methods"].values():
            self.assertTrue(all(0<=v<=1.000001 for k,v in m.items() if k!='novelty_bits_at_k'))

    def test_known_catalog_and_cold_support(self):
        train=[(0,0,5,0),(1,1,5,0)]
        test=[(2,0,5,1),(2,3,5,1)]
        r=evaluate(train,test,self.genres,2,3,4,known_catalog_only=True)
        self.assertEqual(r["candidate_items"],2)
        self.assertEqual(r["excluded_relevant_interactions"],1)
        self.assertEqual(r["segments"]["cold_no_positive"]["users"],1)
        self.assertEqual(r["evaluated_users"],1)
