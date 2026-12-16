import unittest
import numpy as np
from fashion_benchmark import fit_ridge_embedding

class RidgeTests(unittest.TestCase):
    def test_training_separates_simple_classes(self):
        x=np.array([[[0,0],[0,0]],[[1,0],[0,0]],[[255,255],[255,255]],[[254,255],[255,255]]],dtype=np.uint8)
        f=fit_ridge_embedding(x,np.array([0,0,1,1]),alpha=.01)
        z=f(x)
        self.assertEqual(z.shape,(4,2))
        self.assertGreater(float(z[0]@z[1]),float(z[0]@z[3]))
        self.assertTrue(np.isfinite(z).all())
