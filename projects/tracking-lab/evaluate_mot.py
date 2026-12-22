"""Evaluate authorized MOTChallenge annotations with TrackEval; export aggregate metrics only."""
import argparse
import configparser
import csv
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import tempfile

from mot_export import MODELS, predictions, read_detections

METRICS = ("HOTA", "DetA", "AssA", "MOTA", "IDF1", "IDSW")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_sequences(root):
    """Use actual sequence metadata, never infer length from nonempty detections."""
    sequences = {}
    manifest = {}
    for folder in sorted(root.iterdir()):
        info = folder / "seqinfo.ini"
        if not folder.is_dir() or not info.is_file():
            continue
        config = configparser.ConfigParser()
        config.read(info, encoding="utf-8")
        count = config.getint("Sequence", "seqLength")
        if count < 1:
            raise ValueError(f"{folder.name}: invalid seqLength")
        paths = [info, folder / "gt" / "gt.txt", folder / "det" / "det.txt"]
        if not all(path.is_file() for path in paths):
            raise ValueError(f"{folder.name}: missing annotations or detections")
        sequences[folder.name] = count
        manifest[folder.name] = {
            "frames": count,
            "sha256": {str(path.relative_to(folder)): digest(path) for path in paths},
        }
    if not sequences:
        raise ValueError("No complete MOT sequences found")
    return sequences, manifest


def read_summary(path):
    rows = path.read_text().splitlines()
    if len(rows) != 2:
        raise ValueError("Unexpected TrackEval summary")
    keys, values = (row.split() for row in rows)
    if len(keys) != len(values) or len(set(keys)) != len(keys):
        raise ValueError("Malformed TrackEval summary")
    result = dict(zip(keys, map(float, values)))
    metrics = {key: result[key] for key in METRICS}
    if not all(math.isfinite(value) for value in metrics.values()):
        raise ValueError("Nonfinite TrackEval result")
    if metrics["IDSW"] < 0 or not metrics["IDSW"].is_integer():
        raise ValueError("Invalid ID switch count")
    metrics["IDSW"] = int(metrics["IDSW"])
    return metrics


def evaluate(root, benchmark="MOT17", confidence=0.0, synthetic=False):
    if not math.isfinite(confidence):
        raise ValueError("Confidence threshold must be finite")
    if benchmark not in ("MOT16", "MOT17", "MOT20"):
        raise ValueError("Unsupported benchmark convention")
    root = Path(root).resolve()
    sequences, manifest = read_sequences(root)
    import trackeval

    with tempfile.TemporaryDirectory(prefix="portfolio-trackeval-") as directory:
        work = Path(directory)
        for sequence, count in sequences.items():
            frames = read_detections(root / sequence / "det" / "det.txt", confidence)
            for name, model in MODELS.items():
                target = work / "trackers" / name / "data" / f"{sequence}.txt"
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("w", newline="") as stream:
                    csv.writer(stream).writerows(predictions(frames, model(.2, 3), count))

        dataset = trackeval.datasets.MotChallenge2DBox({
            "GT_FOLDER": str(root), "TRACKERS_FOLDER": str(work / "trackers"),
            "OUTPUT_FOLDER": str(work / "metrics"), "TRACKERS_TO_EVAL": list(MODELS),
            "CLASSES_TO_EVAL": ["pedestrian"], "BENCHMARK": benchmark,
            "SPLIT_TO_EVAL": "train", "SKIP_SPLIT_FOL": True,
            "SEQ_INFO": sequences, "DO_PREPROC": True, "PRINT_CONFIG": False,
        })
        evaluator = trackeval.Evaluator({
            "USE_PARALLEL": False, "PRINT_CONFIG": False, "PRINT_RESULTS": False,
            "OUTPUT_SUMMARY": True, "OUTPUT_DETAILED": False, "PLOT_CURVES": False,
            "BREAK_ON_ERROR": True, "TIME_PROGRESS": False,
        })
        evaluator.evaluate([dataset], [
            trackeval.metrics.HOTA(), trackeval.metrics.CLEAR(), trackeval.metrics.Identity(),
        ])
        methods = {
            name: read_summary(work / "metrics" / name / "pedestrian_summary.txt")
            for name in MODELS
        }

    return {
        "scope": "synthetic fixture only" if synthetic else "user-supplied annotated sequences; unofficial local evaluation",
        "engine": "TrackEval", "version": importlib.metadata.version("trackeval"),
        "benchmark_convention": benchmark, "confidence_threshold": confidence,
        "metric_units": {"HOTA": "percent", "DetA": "percent", "AssA": "percent",
                         "MOTA": "percent", "IDF1": "percent", "IDSW": "count"},
        "sequences": manifest, "methods": methods,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Local sequence folders with seqinfo.ini, gt/gt.txt, det/det.txt")
    parser.add_argument("--benchmark", choices=["MOT16", "MOT17", "MOT20"], default="MOT17")
    parser.add_argument("--confidence", type=float, default=0.0)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = evaluate(args.root, args.benchmark, args.confidence)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
