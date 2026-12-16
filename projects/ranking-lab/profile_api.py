"""Local MovieLens profile demo. Load train-only catalog once; no stored preferences."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from recommend_movies import load_catalog,recommend

class Catalog:
    def __init__(self,path):
        self.positive,self.genres,self.titles=load_catalog(path)

    def search(self,query):
        query=query.strip().casefold()
        if len(query)>80:
            raise ValueError("Search too long")
        return [{"id":i+1,"title":title} for i,title in sorted(self.titles.items(),key=lambda x:(x[1].casefold(),x[0])) if query in title.casefold()][:30]

    def profile(self,data):
        if not isinstance(data,dict) or set(data)-{"liked","excluded","k"}:
            raise ValueError("Invalid request")
        def ids(name):
            values=data.get(name,[])
            if not isinstance(values,list) or len(values)>30 or any(type(i) is not int or i-1 not in self.titles for i in values):
                raise ValueError("Invalid movie IDs")
            return [i-1 for i in values]
        liked,excluded=ids("liked"),ids("excluded")
        if set(liked)&set(excluded):
            raise ValueError("A movie cannot be both liked and excluded")
        k=data.get("k",10)
        if type(k) is not int or not 1<=k<=20:
            raise ValueError("Invalid result count")
        rows=recommend(self.positive,self.genres,liked,excluded,k)
        return {"mode":"hybrid" if liked else "popularity","recommendations":[{"id":i+1,"title":self.titles[i],"score":v} for i,v in rows]}

def handler(catalog):
    class API(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(10)
        def send_body(self,status,body,kind="application/json"):
            self.send_response(status)
            self.send_header("Content-Type",kind)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)
        def reply(self,status,data):
            self.send_body(status,json.dumps(data,allow_nan=False).encode())
        def do_GET(self):
            url=urlsplit(self.path)
            if url.path=="/":
                self.send_body(200,Path(__file__).with_name("profile_ui.html").read_bytes(),"text/html; charset=utf-8")
            elif url.path=="/healthz":
                self.reply(200,{"status":"ok"})
            elif url.path=="/v1/catalog":
                try:
                    query=parse_qs(url.query,keep_blank_values=True,max_num_fields=4).get("q",[""])[0]
                    self.reply(200,{"movies":catalog.search(query)})
                except ValueError:
                    self.reply(400,{"error":"Invalid search"})
            else:
                self.reply(404,{"error":"not found"})
        def do_POST(self):
            if self.path!="/v1/recommend":
                self.reply(404,{"error":"not found"})
                return
            if self.headers.get_content_type()!="application/json":
                self.reply(415,{"error":"application/json required"})
                return
            try:
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=4096:
                    self.reply(413,{"error":"Invalid body size"})
                    return
                result=catalog.profile(json.loads(self.rfile.read(size)))
            except (ValueError,TypeError,UnicodeError,TimeoutError):
                self.reply(400,{"error":"Invalid recommendation request"})
                return
            self.reply(200,result)
        def log_message(self,*args):
            pass
    return API

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset",type=Path)
    p.add_argument("--port",type=int,default=8002)
    a=p.parse_args()
    with HTTPServer(("127.0.0.1",a.port),handler(Catalog(a.dataset))) as server:
        print(f"Local recommendations: http://127.0.0.1:{a.port}",flush=True)
        server.serve_forever()
