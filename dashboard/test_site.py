import tempfile
from pathlib import Path
import unittest
from evidence import assemble
from server import NAMES
from build_site import build_site

class SiteTests(unittest.TestCase):
    def test_build_and_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in NAMES.values():
                (root/name).write_text('{"metric":1}')
            digit=root/"digit.html"
            digit.write_text("<script>const model={};</script>")
            archive=root/"evidence.zip"
            assemble(root,archive,"a"*40,"123",digit)
            with self.assertRaises(ValueError):
                build_site(archive,root/"bad",expected_commit="b"*40)
            build_site(archive,root/"site","a"*40,"123")
            self.assertEqual({p.name for p in (root/"site").iterdir()},{"index.html","observatory.html","digit-demo.html","manifest.json","portfolio-evidence.zip",".nojekyll"})
            self.assertIn("actions/runs/123",(root/"site/index.html").read_text())
            self.assertNotIn("{{COMMIT}}",(root/"site/index.html").read_text())
