"""Local aggregate CSV export for public-video tracking and synthetic stress results."""
import argparse
import csv
import json
import math
from pathlib import Path

def rows(report):
    n=report["detection_regions"]
    if type(n) is not int or n<1:
        raise ValueError("Invalid detection count")
    for name,m in report["methods"].items():
        if m["associations"]!=n:
            raise ValueError("Methods must share the same detections")
        elapsed=m["association_seconds"]
        if not math.isfinite(elapsed) or elapsed<0:
            raise ValueError("Invalid timing")
        yield {"method":name,"input_regions":n,"track_ids":m["unique_track_ids"],
               "association_seconds":elapsed,"association_ms_per_region":1000*elapsed/n}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    with a.out.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=["method","input_regions","track_ids","association_seconds","association_ms_per_region"])
        writer.writeheader()
        writer.writerows(rows(json.loads(a.report.read_text())))
