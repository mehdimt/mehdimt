"""Read-only local API for aggregate benchmark artifacts; no raw records."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlsplit

NAMES={"tracking":"tracking.json","fashion":"fashion.json","ranking":"ranking.json","retail":"retail.json","spiking":"spiking.json"}
STATIC=Path(__file__).with_name("index.html")


def load_results(root):
    data={}
    for key,name in NAMES.items():
        p=root/name
        if p.is_file():
            if p.stat().st_size>4*1024*1024:
                raise ValueError("Unexpected report size")
            value=json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(value,dict):
                raise ValueError("Report must be a JSON object")
            data[key]=value
    return data


def make_handler(root):
    class Handler(BaseHTTPRequestHandler):
        def send(self,status,payload,content_type):
            self.send_response(status)
            self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(payload)))
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src data:; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            path=urlsplit(self.path).path
            if path=="/":
                self.send(200,STATIC.read_bytes(),"text/html; charset=utf-8")
                return
            try:
                if path=="/healthz":
                    value={"status":"ok"}
                elif path=="/api/benchmarks":
                    value=load_results(root)
                else:
                    self.send(404,b'{"error":"not found"}',"application/json")
                    return
                self.send(200,json.dumps(value,allow_nan=False).encode(),"application/json")
            except (ValueError,OSError):
                self.send(503,b'{"error":"benchmark data unavailable"}',"application/json")
    return Handler


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results",type=Path,default=Path("results"))
    p.add_argument("--host",default="127.0.0.1")
    p.add_argument("--port",type=int,default=8000)
    a=p.parse_args()
    with ThreadingHTTPServer((a.host,a.port),make_handler(a.results)) as server:
        print(f"Dashboard: http://{a.host}:{a.port}",flush=True)
        server.serve_forever()
