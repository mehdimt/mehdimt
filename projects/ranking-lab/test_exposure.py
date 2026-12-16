import unittest
import numpy as np
from exposure import context,list_metrics

class ExposureTests(unittest.TestCase):
    def test_novelty_tail_diversity(self):
        counts,g,head=context([(0,0,5,0),(1,0,5,0),(1,1,5,0)],np.eye(3),3)
        a=list_metrics([0],counts,g,head)
        b=list_metrics([1,2],counts,g,head)
        self.assertGreater(b[0],a[0])
        self.assertEqual(b[1],1)
        self.assertEqual(b[2],1)
        self.assertEqual(a[2],0)
