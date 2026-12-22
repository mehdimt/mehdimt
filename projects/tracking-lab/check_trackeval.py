"""Run real TrackEval on deterministic labeled synthetic fixtures; never claim official MOT scores."""
import argparse
import csv
import json
from pathlib import Path
import tempfile

from evaluate_mot import evaluate


def fixture(root, missed=False):
    seq = root / "SYNTHETIC"
    (seq / "gt").mkdir(parents=True)
    (seq / "det").mkdir()
    (seq / "seqinfo.ini").write_text(
        "[Sequence]\nname=SYNTHETIC\nimDir=img1\nframeRate=25\nseqLength=12\n"
        "imWidth=640\nimHeight=480\nimExt=.jpg\n"
    )
    with (seq / "gt" / "gt.txt").open("w", newline="") as gt, (seq / "det" / "det.txt").open("w", newline="") as det:
        truth, detections = csv.writer(gt), csv.writer(det)
        for frame in range(1, 13):
            for identity, x in [(1, 30), (2, 220)]:
                truth.writerow([frame, identity, x, 30, 30, 60, 1, 1, 1])
                if not (missed and frame == 6 and identity == 2):
                    detections.writerow([frame, -1, x, 30, 30, 60, 1, -1, -1, -1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        fixture(root / "perfect")
        fixture(root / "missing", missed=True)
        perfect = evaluate(root / "perfect", synthetic=True)
        missing = evaluate(root / "missing", synthetic=True)
    for name in perfect["methods"]:
        baseline = perfect["methods"][name]
        degraded = missing["methods"][name]
        for metric in ("HOTA", "MOTA", "IDF1", "DetA", "AssA"):
            assert abs(baseline[metric] - 100) < 1e-5, (name, metric, baseline)
        assert baseline["IDSW"] == 0, (name, baseline)
        assert degraded["HOTA"] < baseline["HOTA"], (name, degraded)
        assert degraded["MOTA"] < baseline["MOTA"], (name, degraded)
    report = json.loads(args.report.read_text())
    report["trackeval_integration"] = {
        "scope": "synthetic fixture only; not an official MOT benchmark",
        "engine": perfect["engine"], "version": perfect["version"],
        "perfect": perfect, "missing_detection": missing,
    }
    args.report.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(report["trackeval_integration"], allow_nan=False))


if __name__ == "__main__":
    main()
