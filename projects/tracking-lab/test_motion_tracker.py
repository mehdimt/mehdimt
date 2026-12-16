import unittest
from motion_tracker import MotionTracker


class MotionTests(unittest.TestCase):
    def test_motion_bridges_missing_frame(self):
        tracker = MotionTracker(threshold=.2, max_missed=2)
        tracker.update([(0, 0, 10, 10)])
        tracker.update([(4, 0, 14, 10)])
        tracker.update([])
        self.assertEqual(tracker.update([(12, 0, 22, 10)])[0][0], 1)

    def test_assignment_exclusive(self):
        tracker = MotionTracker()
        tracker.update([(0, 0, 10, 10)])
        ids = [i for i, _ in tracker.update([(1, 0, 11, 10), (2, 0, 12, 10)])]
        self.assertEqual(len(set(ids)), 2)

    def test_expiry(self):
        tracker = MotionTracker(max_missed=0)
        tracker.update([(0, 0, 10, 10)])
        tracker.update([])
        self.assertEqual(tracker.update([(0, 0, 10, 10)])[0][0], 2)

    def test_invalid_is_atomic(self):
        tracker = MotionTracker()
        tracker.update([(0, 0, 10, 10)])
        with self.assertRaises(ValueError):
            tracker.update([(0, 0, 0, 0)])
        self.assertEqual(tracker.tracks[1].missed, 0)
