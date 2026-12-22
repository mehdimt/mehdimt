import tempfile
import unittest
from pathlib import Path

from check_trackeval import fixture
from evaluate_mot import METRICS, read_sequences, read_summary


class TestTrackEvalAdapter(unittest.TestCase):
    def test_manifest_and_length(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            sequences, manifest = read_sequences(root)
            self.assertEqual(sequences, {"SYNTHETIC": 12})
            self.assertEqual(len(manifest["SYNTHETIC"]["sha256"]), 3)
            self.assertTrue(all(len(value) == 64 for value in manifest["SYNTHETIC"]["sha256"].values()))
            (root / "SYNTHETIC" / "gt" / "gt.txt").unlink()
            with self.assertRaises(ValueError):
                read_sequences(root)

    def test_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "summary.txt"
            path.write_text(" ".join(METRICS) + "\n100 100 100 100 100 0\n")
            self.assertEqual(read_summary(path)["HOTA"], 100)
            self.assertEqual(read_summary(path)["IDSW"], 0)
            path.write_text(" ".join(METRICS) + "\nnan 100 100 100 100 0\n")
            with self.assertRaises(ValueError):
                read_summary(path)


if __name__ == "__main__":
    unittest.main()
