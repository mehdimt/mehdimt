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

    def test_three_methods_and_bounds(self):
        r=evaluate(self.train,[(0,1,5,1),(2,3,5,1)],self.genres,2,3,4)
        self.assertEqual(r["evaluated_users"],2)
        self.assertEqual(len(r["methods"]),3)
        for m in r["methods"].values():
            self.assertTrue(all(0<=v<=1.000001 for v in m.values()))
