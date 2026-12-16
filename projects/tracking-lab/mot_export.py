"""Export tracker predictions in MOTChallenge format from authorized detection files."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path
from tracker import Tracker, validate_box
from motion_tracker import MotionTracker
from kalman_tracker import KalmanTracker

MODELS={"greedy":Tracker,"velocity":MotionTracker,"kalman":KalmanTracker}


def read_detections(path, confidence=0.0):
    frames=defaultdict(list)
    with path.open(newline="") as stream:
        for line in csv.reader(stream):
            if not line:
                continue
            if len(line)<7:
                raise ValueError("Expected MOT detection row with at least seven columns")
            frame=int(line[0])
            x,y,w,h,score=map(float,line[2:7])
            if frame<1:
                raise ValueError("MOT frame numbers are one-based")
            box=(x,y,x+w,y+h)
            validate_box(box)
            if score>=confidence:
                frames[frame].append(box)
    return frames


def predictions(frames, model, frame_count):
    if frame_count<1 or (frames and max(frames)>frame_count):
        raise ValueError("Invalid sequence length")
    for frame in range(1,frame_count+1):
        for tid,box in model.update(frames.get(frame,[])):
            x,y,x2,y2=box
            yield [frame,tid,x,y,x2-x,y2-y,1,-1,-1,-1]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("detections",type=Path)
    p.add_argument("--frames",type=int,required=True)
    p.add_argument("--method",choices=MODELS,default="kalman")
    p.add_argument("--confidence",type=float,default=0.0)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    frames=read_detections(a.detections,a.confidence)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open("w",newline="") as stream:
        csv.writer(stream).writerows(predictions(frames,MODELS[a.method](.2,3),a.frames))
