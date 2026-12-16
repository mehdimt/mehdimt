"""Local JSON inference API for the trusted Fashion-MNIST model bundle."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import numpy as np

def parse_query(payload):
    if not isinstance(payload,dict) or set(payload)-{"pixels","k"} or "pixels" not in payload:
        raise ValueError("Expected pixels and optional k")
    pixels=payload["pixels"]
    if not isinstance(pixels,list) or len(pixels)!=784 or any(type(v) is not int or not 0<=v<=255 for v in pixels):
        raise ValueError("Expected 784 integers in [0,255]")
    k=payload.get("k",5)
    if type(k) is not int or not 1<=k<=20:
        raise ValueError("Expected k from 1 to 20")
    return np.array(pixels,dtype=np.uint8).reshape(28,28),k

def handler(engine):
    class API(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(10)
        def reply(self,status,data):
            body=json.dumps(data,allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            if self.path=="/":
                body=Path(__file__).with_name("search_ui.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("Content-Length",str(len(body)))
                self.send_header("Cache-Control","no-store")
                self.send_header("X-Content-Type-Options","nosniff")
                self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
                self.end_headers()
                self.wfile.write(body)
            elif self.path=="/healthz":
                self.reply(200,{"status":"ok","domain":"Fashion-MNIST"})
            else:
                self.reply(404,{"error":"not found"})
        def do_POST(self):
            if self.path!="/v1/search":
                self.reply(404,{"error":"not found"})
                return
            if self.headers.get_content_type()!="application/json":
                self.reply(415,{"error":"application/json required"})
                return
            try:
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=8192:
                    self.reply(413,{"error":"body size outside limit"})
                    return
                image,k=parse_query(json.loads(self.rfile.read(size)))
                result=engine.search(image,k)
            except (ValueError,TypeError,UnicodeError,TimeoutError):
                self.reply(400,{"error":"invalid search request"})
                return
            self.reply(200,result)
        def log_message(self,*args):
            pass
    return API

if __name__=="__main__":
    from model_bundle import SearchEngine
    import torch
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("--port",type=int,default=8001)
    a=p.parse_args()
    torch.set_num_threads(2)
    with HTTPServer(("127.0.0.1",a.port),handler(SearchEngine(a.bundle))) as server:
        print(f"Local inference at http://127.0.0.1:{a.port}",flush=True)
        server.serve_forever()
