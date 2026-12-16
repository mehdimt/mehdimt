import unittest
from lifecycle import Lifecycle

class LifecycleTests(unittest.TestCase):
    def test_gap_and_singleton(self):
        x=Lifecycle()
        x.update(1,[1,2])
        x.update(2,[])
        x.update(3,[1])
        r=x.summary()
        self.assertEqual(r["track_count"],2)
        self.assertEqual(r["median_span_frames"],2)
        self.assertEqual(r["single_observation_share"],.5)
        self.assertEqual(r["internal_gap_frames"],1)
        with self.assertRaises(ValueError):
            x.update(3,[1])
