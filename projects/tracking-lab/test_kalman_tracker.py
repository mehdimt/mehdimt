import unittest
import numpy as np
from kalman_tracker import KalmanTracker

class KalmanTests(unittest.TestCase):
    def test_constant_motion_gap(self):
        t=KalmanTracker(.2,2)
        for x in [0,3,6,9]:
            self.assertEqual(t.update([(x,0,x+10,10)])[0][0],1)
        t.update([])
        self.assertEqual(t.update([(15,0,25,10)])[0][0],1)

    def test_covariance(self):
        t=KalmanTracker()
        t.update([(0,0,10,10)])
        t.update([(1,0,11,10)])
        P=t.tracks[1].P
        self.assertTrue(np.allclose(P,P.T))
        self.assertTrue(np.linalg.eigvalsh(P).min()>0)

    def test_expiry(self):
        t=KalmanTracker(max_missed=0)
        t.update([(0,0,10,10)])
        t.update([])
        self.assertEqual(t.update([(0,0,10,10)])[0][0],2)

    def test_invalid_is_atomic(self):
        t=KalmanTracker()
        t.update([(0,0,10,10)])
        x=t.tracks[1].x.copy()
        with self.assertRaises(ValueError):
            t.update([(0,0,0,0)])
        self.assertTrue(np.array_equal(x,t.tracks[1].x))
