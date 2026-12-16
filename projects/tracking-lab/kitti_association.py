"""Optional association-only evaluation on user-authorized KITTI training labels.

Ground-truth boxes are used as oracle detections; identities are not input to the tracker.
This is NOT the official KITTI tracking benchmark and does not measure detection accuracy.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import numpy as np
from scipy.optimize import linear_sum_assignment
from tracker import Tracker, validate_box
from motion_tracker import MotionTracker
from kalman_tracker import KalmanTracker


def parse_labels(path, category):
    frames = defaultdict(list)
    for line in path.read_text().splitlines():
        p = line.split()
        if not p:
            continue
        if len(p) < 10:
            raise ValueError("Unexpected KITTI label format")
        if p[2] == category and int(p[1]) >= 0:
            box = tuple(map(float, p[6:10]))
            validate_box(box)
            frames[int(p[0])].append((int(p[1]), box))
    return frames


def associate(frames, model, seed=42):
    if not frames:
        return {"boxes": 0, "switches": 0, "identity_matches": 0}
    rng = random.Random(seed)
    previous = {}
    counts = Counter()
    switches = total = 0
    for frame in range(min(frames), max(frames)+1):
        observations = list(frames.get(frame, []))
        rng.shuffle(observations)
        output = model.update([b for _, b in observations])
        for (gt, _), (pred, _) in zip(observations, output):
            total += 1
            counts[gt, pred] += 1
            if gt in previous and previous[gt] != pred:
                switches += 1
            previous[gt] = pred
    gt_ids, pred_ids = sorted({a for a, _ in counts}), sorted({b for _, b in counts})
    matrix = np.array([[counts[a, b] for b in pred_ids] for a in gt_ids])
    rows, cols = linear_sum_assignment(matrix, maximize=True)
    return {"boxes": total, "switches": switches, "identity_matches": int(matrix[rows, cols].sum())}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("label_directory", type=Path)
    p.add_argument("--category", choices=["Car", "Pedestrian"], default="Car")
    a = p.parse_args()
    paths = sorted(a.label_directory.glob("*.txt"))
    if not paths:
        p.error("Supply the authorized KITTI training label directory")
    totals = {}
    for name, factory in [("greedy_iou", Tracker), ("velocity_assignment", MotionTracker), ("kalman_assignment", KalmanTracker)]:
        rows = [associate(parse_labels(path, a.category), factory(.2, 3)) for path in paths]
        sums = {key: sum(r[key] for r in rows) for key in ["boxes", "switches", "identity_matches"]}
        sums["oracle_identity_agreement"] = sums["identity_matches"]/sums["boxes"] if sums["boxes"] else None
        totals[name] = sums
    print(json.dumps({"protocol": "oracle boxes, non-official association diagnostics", "sequences": len(paths),
                      "category": a.category, "methods": totals}, indent=2))
