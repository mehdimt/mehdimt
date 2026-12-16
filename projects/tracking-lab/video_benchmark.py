"""Process public sample video; report anonymous moving-region statistics only."""
import argparse
import json
from pathlib import Path
from time import perf_counter
import cv2
from tracker import Tracker
from motion_tracker import MotionTracker
from kalman_tracker import KalmanTracker
from lifecycle import Lifecycle


def run(path, limit=250):
    if limit <= 20:
        raise ValueError("More than 20 frames required")
    cv2.setNumThreads(1)
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError("Cannot decode input video")
    subtract = cv2.createBackgroundSubtractorMOG2(history=200, varThreshold=24, detectShadows=False)
    trackers = {"greedy_iou": Tracker(.2, 3), "velocity_assignment": MotionTracker(.2, 3), "kalman_assignment": KalmanTracker(.2, 3)}
    counts = {name: {"track_ids": set(), "associations": 0, "seconds": 0.0} for name in trackers}
    lifecycles = {name:Lifecycle() for name in trackers}
    frames, detections = 0, 0
    start = perf_counter()
    try:
        while frames < limit:
            ok, frame = cap.read()
            if not ok:
                break
            frames += 1
            mask = subtract.apply(frame)
            if frames <= 20:
                continue
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7)))
            n, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
            boxes = sorted((float(x), float(y), float(x+w), float(y+h))
                           for x, y, w, h, area in stats[1:n] if area >= 120 and w >= 6 and h >= 10)
            detections += len(boxes)
            for name, model in trackers.items():
                t = perf_counter()
                output = model.update(boxes)
                counts[name]["seconds"] += perf_counter() - t
                counts[name]["track_ids"].update(i for i, _ in output)
                counts[name]["associations"] += len(output)
                lifecycles[name].update(frames,[i for i,_ in output])
    finally:
        cap.release()
    if frames <= 20 or not detections:
        raise ValueError("Insufficient decoded frames or detections")
    result = {"protocol": "unlabelled motion-region demo, not MOT accuracy", "decoded_frames": frames,
              "warmup_frames": 20, "detection_regions": detections, "opencv": cv2.__version__,
              "pipeline_fps": frames / (perf_counter()-start), "methods": {}}
    for name, row in counts.items():
        result["methods"][name] = {"unique_track_ids": len(row["track_ids"]), "associations": row["associations"],
                                   "association_seconds": row["seconds"]}
    result["track_lifecycle"]={name:value.summary() for name,value in lifecycles.items()}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--frames", type=int, default=250)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.video, args.frames)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
