"""Validate the produced evidence archive and the actual embedded HTML."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from server import NAMES

def verify(path):
    with ZipFile(path) as z:
        manifest=json.loads(z.read("manifest.json"))
        expected={f"reports/{name}" for name in NAMES.values()}|{"index.html","digit-demo.html"}
        assert set(manifest["files"])==expected
        assert set(z.namelist())==expected|{"manifest.json","READ-ME.txt"}
        for name,meta in manifest["files"].items():
            value=z.read(name)
            assert len(value)==meta["bytes"]
            assert hashlib.sha256(value).hexdigest()==meta["sha256"]
        assert b"benchmark-data" in z.read("index.html")
        assert b"const model=" in z.read("digit-demo.html")
    print("Evidence package allowlist, contents and hashes verified")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("archive",type=Path)
    verify(p.parse_args().archive)
