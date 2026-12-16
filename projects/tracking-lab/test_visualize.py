import tempfile
from pathlib import Path
import unittest
from visualize import color,render

class VisualizeTests(unittest.TestCase):
    def test_color_deterministic(self):
        self.assertEqual(color(5),color(5))
        self.assertNotEqual(color(5),color(6))
        self.assertTrue(all(0<=v<=255 for v in color(5)))

    def test_reject_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.avi"
            with self.assertRaises(ValueError):
                render(p,p)
            q=Path(d)/"existing.avi"
            q.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                render(p,q)
            self.assertEqual(q.read_bytes(),b"keep")
