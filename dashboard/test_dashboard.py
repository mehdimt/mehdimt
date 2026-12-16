import json
from pathlib import Path
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
from server import make_handler,load_results,NAMES
from export import build

class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)

    def test_empty(self):
        self.assertEqual(load_results(self.root),{})

    def test_export_requires_all(self):
        with self.assertRaises(ValueError):
            build(self.root)

    def test_export_escapes_markup(self):
        for name in NAMES.values():
            (self.root/name).write_text(json.dumps({"test":"</script><script>"}))
        html=build(self.root)
        self.assertIn("benchmark-data",html)
        self.assertNotIn("</script><script>",html)

    def test_http_endpoints(self):
        (self.root/"tracking.json").write_text('{"decoded_frames":250}')
        (self.root/"private.json").write_text('{"secret":1}')
        with ThreadingHTTPServer(("127.0.0.1",0),make_handler(self.root)) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            base="http://127.0.0.1:"+str(server.server_port)
            try:
                with urlopen(base+"/api/benchmarks") as r:
                    self.assertEqual(json.load(r),{"tracking":{"decoded_frames":250}})
                with urlopen(base+"/") as r:
                    self.assertIn(b"Benchmark Observatory",r.read())
                with self.assertRaises(HTTPError) as err:
                    urlopen(base+"/private.json")
                self.assertEqual(err.exception.code,404)
            finally:
                server.shutdown()
                thread.join()
