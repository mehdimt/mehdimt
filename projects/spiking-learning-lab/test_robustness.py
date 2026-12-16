import unittest
import numpy as np
from robustness import perturb

class PerturbationTests(unittest.TestCase):
    def test_fixed_bounded_perturbations(self):
        x=np.full((30,64),.5)
        for c in ["gaussian","pixel_dropout"]:
            a=perturb(x,c,42)
            self.assertTrue(np.array_equal(a,perturb(x,c,42)))
            self.assertTrue(np.all((a>=0)&(a<=1)))
            self.assertFalse(np.array_equal(a,x))
        self.assertTrue(np.array_equal(perturb(x,"clean",42),x))
