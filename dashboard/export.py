"""Create an offline, interactive HTML report from the actual aggregate artifacts."""
import argparse
import json
from pathlib import Path
from server import load_results, STATIC, NAMES


def build(root):
    data=load_results(root)
    if set(data)!=set(NAMES):
        raise ValueError("All five generated benchmark reports are required")
    encoded=json.dumps(data,allow_nan=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    html=STATIC.read_text()
    return html.replace("<script>","<script type=\"application/json\" id=\"benchmark-data\">"+encoded+"</script>\n<script>",1)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(build(a.results),encoding="utf-8")
