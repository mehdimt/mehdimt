import unittest
import numpy as np
from fashion_benchmark import sample, pixel_features, gradient_features, evaluate


class FashionBenchmarkTests(unittest.TestCase):
    def test_sampling_balanced(self):
        labels = np.repeat(np.arange(3), 5)
        ids = sample(labels, 2, 42)
        self.assertEqual(np.bincount(labels[ids]).tolist(), [2,2,2])
        self.assertEqual(ids.tolist(), sample(labels,2,42).tolist())

    def test_features_finite(self):
        blank = np.zeros((2,28,28), dtype=np.uint8)
        for f in [pixel_features, gradient_features]:
            self.assertTrue(np.isfinite(f(blank)).all())
        self.assertEqual(gradient_features(blank).shape, (2,144))

    def test_perfect_retrieval(self):
        eye = np.eye(3,dtype=np.float32)
        r = evaluate(eye,np.arange(3),eye,np.arange(3),1)
        self.assertEqual(r["map_at_k"],1)
        self.assertEqual(r["recall_at_k"],1)

    def test_recall_denominator(self):
        g = np.array([[1.,0.],[1.,0.],[0.,1.]])
        r = evaluate(g,np.array([0,0,1]),g[:1],np.array([0]),1)
        self.assertEqual(r["recall_at_k"],0.5)
