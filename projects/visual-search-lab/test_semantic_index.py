import unittest
import numpy as np
from semantic_index import CosineIndex,overlap_at_k,precision_at_k

class IndexTests(unittest.TestCase):
    def test_exact_cosine_and_approximate(self):
        x=np.random.default_rng(42).normal(size=(100,16)).astype(np.float32)
        exact=CosineIndex(x)
        scores,ids=exact.search(x[:10],5)
        self.assertTrue(np.array_equal(ids[:,0],np.arange(10)))
        self.assertTrue(np.allclose(scores[:,0],1))
        self.assertTrue(np.allclose(scores,np.sort(exact.vectors[:10]@exact.vectors.T,axis=1)[:,-5:][:,::-1],atol=1e-6))
        _,other=CosineIndex(x,True).search(x[:10],5)
        self.assertGreaterEqual(overlap_at_k(ids,other),.95)
        self.assertEqual(precision_at_k(np.array([[0,1]]),np.array([0,1]),np.array([0])),.5)

    def test_invalid(self):
        for x in [np.zeros((2,3)),np.array([[np.nan]]),np.empty((0,2))]:
            with self.assertRaises(ValueError):
                CosineIndex(x)
        model=CosineIndex(np.eye(3))
        for k in [0,4,True]:
            with self.assertRaises(ValueError):
                model.search(np.eye(3),k)
        with self.assertRaises(ValueError):
            model.search(np.eye(2))
