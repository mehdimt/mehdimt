import unittest
import numpy as np
from experiment import FeatureMap

class StepBudgetTests(unittest.TestCase):
    def test_spike_count_integral(self):
        x=np.full((3,64),.5)
        for steps in [4,8,16,24,48]:
            _,rate=FeatureMap().spiking(x,steps)
            self.assertTrue(np.allclose(rate*steps,np.rint(rate*steps)))
            self.assertTrue(np.all((rate>=0)&(rate<=1)))
