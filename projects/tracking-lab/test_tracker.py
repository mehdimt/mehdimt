import unittest
from tracker import Tracker, iou


class TrackerTests(unittest.TestCase):
    def test_overlap(self):
        self.assertAlmostEqual(iou((0, 0, 10, 10), (5, 0, 15, 10)), 1/3)

    def test_no_overlap(self):
        self.assertEqual(iou((0, 0, 1, 1), (1, 0, 2, 1)), 0)

    def test_invalid_box(self):
        with self.assertRaises(ValueError):
            iou((0, 0, 0, 2), (0, 0, 1, 1))

    def test_reordered_detections_keep_identity(self):
        tracker = Tracker()
        tracker.update([(0, 0, 10, 10), (40, 0, 50, 10)])
        results = tracker.update([(41, 0, 51, 10), (2, 0, 12, 10)])
        self.assertEqual([tid for tid, _ in results], [2, 1])

    def test_one_frame_gap(self):
        tracker = Tracker(max_missed=1)
        tracker.update([(0, 0, 10, 10)])
        tracker.update([])
        self.assertEqual(tracker.update([(1, 0, 11, 10)])[0][0], 1)

    def test_expired_track(self):
        tracker = Tracker(max_missed=0)
        tracker.update([(0, 0, 10, 10)])
        tracker.update([])
        self.assertEqual(tracker.update([(0, 0, 10, 10)])[0][0], 2)

    def test_one_to_one(self):
        tracker = Tracker()
        tracker.update([(0, 0, 10, 10)])
        self.assertEqual([tid for tid, _ in tracker.update([(0, 0, 10, 10), (0, 0, 10, 10)])], [1, 2])

    def test_invalid_update_is_atomic(self):
        tracker = Tracker()
        tracker.update([(0, 0, 10, 10)])
        with self.assertRaises(ValueError):
            tracker.update([(0, 0, 0, 0)])
        self.assertEqual(tracker.tracks[1].missed, 0)

    def test_invalid_configuration(self):
        with self.assertRaises(ValueError):
            Tracker(threshold=0)
