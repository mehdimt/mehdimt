"""Build a downloadable evidence pack from the five actual experiment reports."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from server import NAMES,load_results
from export import build

def assemble(root,output,commit,run_id,digit=None):
    data=load_results(root)
    if set(data)!=set(NAMES):
        raise ValueError("Five reports required")
    if len(commit)!=40 or any(c not in "0123456789abcdef" for c in commit) or not str(run_id).isdigit():
        raise ValueError("Invalid source revision or run ID")
    entries={f"reports/{name}":(root/name).read_bytes() for name in NAMES.values()}
    entries["index.html"]=build(root).encode("utf-8")
    if digit:
        if not digit.is_file() or digit.stat().st_size>4*1024*1024:
            raise ValueError("Invalid offline digit demo")
        entries["digit-demo.html"]=digit.read_bytes()
    manifest={"format_version":1,"source_commit":commit,"ci_run":str(run_id),
              "ci_url":f"https://github.com/mehdimt/mehdimt/actions/runs/{run_id}",
              "scope":"Aggregate public-data experiments; no raw datasets, movie ratings, customer IDs or test fixtures.",
              "files":{name:{"sha256":hashlib.sha256(value).hexdigest(),"bytes":len(value)} for name,value in sorted(entries.items())}}
    entries["manifest.json"]=(json.dumps(manifest,indent=2,allow_nan=False)+"\n").encode()
    entries["READ-ME.txt"]=("Mehdi Talebi | Benchmark evidence\nOpen index.html locally. If present, digit-demo.html runs offline.\n"
      "See manifest.json for source revision and hashes. Verify the complete CI result at the linked run.\n"
      "Fashion-MNIST example images: Zalando SE (2017), MIT.\n"
      "No official MOT accuracy, production forecasting SLA or original BLS reproduction is claimed.\n").encode()
    output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(output,"w",compression=ZIP_DEFLATED) as z:
        for name,value in sorted(entries.items()):
            z.writestr(name,value)
    with ZipFile(output) as z:
        if z.testzip() is not None:
            raise ValueError("Archive corruption")
        for name,meta in manifest["files"].items():
            value=z.read(name)
            if hashlib.sha256(value).hexdigest()!=meta["sha256"] or len(value)!=meta["bytes"]:
                raise ValueError("Archive integrity mismatch")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--commit",required=True)
    p.add_argument("--run-id",required=True)
    p.add_argument("--digit",type=Path)
    a=p.parse_args()
    print(json.dumps(assemble(a.results,a.out,a.commit,a.run_id,a.digit),indent=2))
