"""Educational IoU-based multi-object tracking baseline (Python 3.12)."""
from dataclasses import dataclass
from math import isfinite

Box = tuple[float, float, float, float]


def validate_box(box: Box) -> None:
    if len(box) != 4 or not all(isfinite(x) for x in box):
        raise ValueError("Expected four finite xyxy coordinates")
    if box[2] <= box[0] or box[3] <= box[1]:
        raise ValueError("Box must have positive area")


def iou(a: Box, b: Box) -> float:
    validate_box(a)
    validate_box(b)
    intersection = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(
        0, min(a[3], b[3]) - max(a[1], b[1])
    )
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return intersection / (area_a + area_b - intersection)


@dataclass
class Track:
    box: Box
    missed: int = 0


class Tracker:
    """Greedy, one-to-one matching of detections to active tracks."""
    def __init__(self, threshold: float = 0.3, max_missed: int = 1):
        if not 0 < threshold <= 1 or type(max_missed) is not int or max_missed < 0:
            raise ValueError("Invalid tracking parameters")
        self.threshold = threshold
        self.max_missed = max_missed
        self.tracks: dict[int, Track] = {}
        self.next_id = 1

    def update(self, detections: list[Box]) -> list[tuple[int, Box]]:
        boxes = [tuple(box) for box in detections]
        for box in boxes:
            validate_box(box)
        candidates = sorted(
            (-iou(track.box, box), tid, j)
            for tid, track in self.tracks.items()
            for j, box in enumerate(boxes)
        )
        assigned: dict[int, int] = {}
        used_tracks: set[int] = set()
        for negative, tid, j in candidates:
            if -negative < self.threshold:
                break
            if tid not in used_tracks and j not in assigned:
                assigned[j] = tid
                used_tracks.add(tid)
                self.tracks[tid] = Track(boxes[j])
        for tid in list(self.tracks):
            if tid not in used_tracks:
                self.tracks[tid].missed += 1
                if self.tracks[tid].missed > self.max_missed:
                    del self.tracks[tid]
        for j, box in enumerate(boxes):
            if j not in assigned:
                tid = self.next_id
                self.next_id += 1
                assigned[j] = tid
                self.tracks[tid] = Track(box)
        return [(assigned[j], box) for j, box in enumerate(boxes)]


if __name__ == "__main__":
    tracker = Tracker()
    for frame, detections in enumerate([
        [(0, 0, 10, 10), (40, 0, 50, 10)],
        [(41, 0, 51, 10), (2, 0, 12, 10)],
        [(4, 0, 14, 10)],
        [(6, 0, 16, 10), (42, 0, 52, 10)],
    ]):
        print(f"Frame {frame}: {tracker.update(detections)}")
