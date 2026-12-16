"""Fetch only documented public sources; raw datasets stay out of Git."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import ssl
import certifi
import time
from urllib.request import urlopen, Request

FASHION = "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/"
SOURCES = {
    "video": [("vtest.avi", "https://raw.githubusercontent.com/opencv/opencv/4.11.0/samples/data/vtest.avi", None)],
    "fashion": [(name, FASHION + name, checksum) for name, checksum in [
        ("train-images-idx3-ubyte.gz", "8d4fb7e6c68d591d4c3dfef9ec88bf0d"),
        ("train-labels-idx1-ubyte.gz", "25c81989df183df01b3e8a0aad5dffbe"),
        ("t10k-images-idx3-ubyte.gz", "bef4ecab320f06d8554ea6380940ec79"),
        ("t10k-labels-idx1-ubyte.gz", "bb300cfdad3c16e7a12a480ee83cd310"),
    ]],
    "movielens": [("ml-100k.zip", "https://files.grouplens.org/datasets/movielens/ml-100k.zip", None)],
    "retail": [("online-retail.zip", "https://archive.ics.uci.edu/static/public/352/online+retail.zip", None)],
}


def digest(path, algorithm="sha256"):
    h = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tls_context():
    context=ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    return context


def fetch(target, url, expected_md5=None):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.is_file() or (expected_md5 and digest(target, "md5") != expected_md5):
        for attempt in range(3):
            temp = None
            try:
                with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as out:
                    temp = Path(out.name)
                    size = 0
                    with urlopen(Request(url, headers={"User-Agent": "Reproducible-portfolio/1.0"}), timeout=90, context=tls_context()) as response:
                        while chunk := response.read(1024 * 1024):
                            size += len(chunk)
                            if size > 100 * 1024 * 1024:
                                raise ValueError("Dataset exceeds 100 MiB download bound")
                            out.write(chunk)
                if expected_md5 and digest(temp, "md5") != expected_md5:
                    raise ValueError("Dataset MD5 differs from publisher checksum")
                temp.replace(target)
                break
            except Exception:
                if temp is not None:
                    temp.unlink(missing_ok=True)
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    return {"file": target.name, "source": url, "bytes": target.stat().st_size,
            "sha256": digest(target), "publisher_md5_verified": bool(expected_md5)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=SOURCES)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = [fetch(args.out / name, url, md5) for name, url, md5 in SOURCES[args.dataset]]
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))
