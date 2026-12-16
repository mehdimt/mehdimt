import unittest
import numpy as np
from experiment import FeatureMap

class FeatureTests(unittest.TestCase):
    def test_shapes_and_rates(self):
        x=np.ones((5,64))*.5
        a,r=FeatureMap().spiking(x)
        self.assertEqual(a.shape,(5,320))
        self.assertEqual(r.shape,(5,128))
        self.assertTrue(np.all((r>=0)&(r<=1)))
        self.assertTrue(np.isfinite(a).all())

    def test_fixed_seed(self):
        x=np.arange(64)[None,:]/64
        a,r=FeatureMap(seed=51).spiking(x)
        b,s=FeatureMap(seed=51).spiking(x)
        self.assertTrue(np.array_equal(a,b))
        self.assertTrue(np.array_equal(r,s))

    def test_broad_features(self):
        x=np.zeros((4,64))
        self.assertEqual(FeatureMap().broad(x).shape,(4,320))
