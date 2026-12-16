"""End-to-end HTTP inference against the actual trained and reloaded model."""
import argparse
import json
from pathlib import Path
import threading
from http.server import HTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import numpy as np
import torch
from fashion_benchmark import read_idx
from inference_api import handler
from model_bundle import SearchEngine

def run(bundle,data):
    torch.set_num_threads(2)
    engine=SearchEngine(bundle)
    images=read_idx(data/"t10k-images-idx3-ubyte.gz",3)
    image=images[0]
    expected=engine.search(image,5)
    with HTTPServer(("127.0.0.1",0),handler(engine)) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f"http://127.0.0.1:{server.server_port}"
        def request(payload):
            return urlopen(Request(base+"/v1/search",json.dumps(payload).encode(),
                                   {"Content-Type":"application/json"}),timeout=10)
        try:
            with urlopen(base+"/healthz",timeout=10) as response:
                assert json.load(response)["status"]=="ok"
            with request({"pixels":image.reshape(-1).tolist(),"k":5}) as response:
                actual=json.load(response)
            assert actual["predicted_category"]==expected["predicted_category"]
            assert len(actual["matches"])==5
            for left,right in zip(actual["matches"],expected["matches"]):
                assert left["category"]==right["category"]
                assert left["image_png"]==right["image_png"]
                assert np.isclose(left["score"],right["score"],atol=1e-6)
            try:
                request({"pixels":[999]*784})
            except HTTPError as exc:
                assert exc.code==400
            else:
                raise AssertionError("Invalid image was accepted")
        finally:
            server.shutdown()
            thread.join()
    return {"actual_trained_model_http":True,"held_out_query_index":0,"returned_matches":5,
            "matches_equal_to_direct_inference":True,"invalid_pixel_status":400}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("data",type=Path)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    evidence=run(a.bundle,a.data)
    report=json.loads(a.report.read_text())
    report["http_inference_acceptance"]=evidence
    a.report.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(evidence,indent=2))
