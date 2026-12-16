import json
import threading
import unittest
from http.server import HTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from inference_api import handler,parse_query

class Engine:
    def search(self,image,k):
        return {"shape":list(image.shape),"k":k}

class APITests(unittest.TestCase):
    def test_strict_pixels(self):
        for invalid in [True,-1,256,1.5]:
            with self.assertRaises(ValueError):
                parse_query({"pixels":[invalid]*784})
    def test_http_contract(self):
        with HTTPServer(("127.0.0.1",0),handler(Engine())) as server:
            t=threading.Thread(target=server.serve_forever,daemon=True)
            t.start()
            url=f"http://127.0.0.1:{server.server_port}"
            def post(payload):
                return urlopen(Request(url+"/v1/search",json.dumps(payload).encode(),
                                       {"Content-Type":"application/json"}))
            try:
                with urlopen(url+"/healthz") as r:
                    self.assertEqual(json.load(r)["status"],"ok")
                with post({"pixels":[0]*784,"k":3}) as r:
                    self.assertEqual(json.load(r),{"shape":[28,28],"k":3})
                with self.assertRaises(HTTPError) as err:
                    post({"pixels":[0]})
                self.assertEqual(err.exception.code,400)
            finally:
                server.shutdown()
                t.join()
