import unittest
import numpy as np
from bpr import fit_bpr

class BPRTests(unittest.TestCase):
    def test_repeatable_finite_and_cold(self):
        p=np.array([[1,0,0],[1,1,0],[0,0,0]],dtype=np.float32)
        a=fit_bpr(p,p.astype(bool),rank=3,epochs=2)
        b=fit_bpr(p,p.astype(bool),rank=3,epochs=2)
        self.assertTrue(np.array_equal(a,b))
        self.assertTrue(np.isfinite(a).all())
        self.assertGreater(a[2,0],a[2,1])
        self.assertTrue((a[:,2]==-1e6).all())
