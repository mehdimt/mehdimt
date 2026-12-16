from pathlib import Path
import tempfile
import unittest
from tracker import Tracker
from mot_export import read_detections, predictions


class MOTExportTests(unittest.TestCase):
    def test_gap_and_format(self):
        rows=list(predictions({1:[(0,0,10,10)],3:[(0,0,10,10)]},Tracker(max_missed=1),3))
        self.assertEqual(rows,[[1,1,0,0,10,10,1,-1,-1,-1],[3,1,0,0,10,10,1,-1,-1,-1]])

    def test_read_confidence_and_xywh(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"det.txt"
            path.write_text("1,-1,2,3,4,5,0.8,-1,-1,-1\n2,-1,0,0,1,1,0.1,-1,-1,-1\n")
            self.assertEqual(dict(read_detections(path,.5)),{1:[(2.,3.,6.,8.)]})

    def test_reject_out_of_sequence(self):
        with self.assertRaises(ValueError):
            list(predictions({3:[]},Tracker(),2))
