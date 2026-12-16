import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from evidence import assemble
from server import NAMES

class EvidenceTests(unittest.TestCase):
    def test_exact_allowlist_and_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in NAMES.values():
                (root/name).write_text('{"example": 1}')
            (root/"private.json").write_text('{"secret":1}')
            output=root/"evidence.zip"
            m=assemble(root,output,"a"*40,"123")
            with ZipFile(output) as z:
                self.assertEqual(len(z.namelist()),8)
                self.assertNotIn("private.json",z.namelist())
                self.assertEqual(json.loads(z.read("manifest.json")),m)
                for name,meta in m["files"].items():
                    self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),meta["sha256"])
    def test_incomplete_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                assemble(Path(d),Path(d)/"out.zip","a"*40,"123")
