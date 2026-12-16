"""Constant-velocity tracking with globally optimized gated assignment."""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import linear_sum_assignment
from tracker import iou, validate_box, Box


@dataclass
class State:
    box: np.ndarray
    velocity: np.ndarray
    missed: int = 0


class MotionTracker:
    def __init__(self, threshold=0.2, max_missed=3):
        if not 0 < threshold <= 1 or type(max_missed) is not int or max_missed < 0:
            raise ValueError("Invalid tracking parameters")
        self.threshold, self.max_missed = threshold, max_missed
        self.tracks: dict[int, State] = {}
        self.next_id = 1

    def update(self, detections: list[Box]):
        boxes = [tuple(b) for b in detections]
        for b in boxes:
            validate_box(b)
        arrays = [np.asarray(b, dtype=float) for b in boxes]
        ids = sorted(self.tracks)
        predicted = {}
        for tid in ids:
            state = self.tracks[tid]
            # Translate the box by center velocity; preserve its dimensions.
            predicted[tid] = state.box + state.velocity * (state.missed + 1)
        matched = {}
        used = set()
        if ids and boxes:
            scores = np.array([[iou(tuple(predicted[tid]), b) for b in boxes] for tid in ids])
            # Reward cardinality before IoU: no invalid pair may displace a valid match.
            reward = np.where(scores >= self.threshold, len(ids) + len(boxes) + scores, 0)
            rows, cols = linear_sum_assignment(reward, maximize=True)
            for i, j in zip(rows, cols):
                if scores[i, j] < self.threshold:
                    continue
                tid = ids[i]
                old = self.tracks[tid]
                delta = (arrays[j] - old.box) / (old.missed + 1)
                dx, dy = (delta[0] + delta[2]) / 2, (delta[1] + delta[3]) / 2
                self.tracks[tid] = State(arrays[j], np.array([dx, dy, dx, dy]))
                matched[j] = tid
                used.add(tid)
        for tid in ids:
            if tid not in used:
                self.tracks[tid].missed += 1
                if self.tracks[tid].missed > self.max_missed:
                    del self.tracks[tid]
        for j, b in enumerate(arrays):
            if j not in matched:
                tid = self.next_id
                self.next_id += 1
                self.tracks[tid] = State(b, np.zeros(4))
                matched[j] = tid
        return [(matched[j], b) for j, b in enumerate(boxes)]
