import unittest
from diagnostics import rows

class DiagnosticsTests(unittest.TestCase):
    def test_comparable_inputs(self):
        r={"detection_regions":10,"methods":{"kalman":{"associations":10,"unique_track_ids":2,"association_seconds":.02}}}
        self.assertEqual(list(rows(r))[0]["association_ms_per_region"],2)
        r["methods"]["kalman"]["associations"]=9
        with self.assertRaises(ValueError):
            list(rows(r))
