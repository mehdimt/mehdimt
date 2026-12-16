"""Seeded synthetic association stress test with known identities and missed observations.

Reports identity agreement and switches, not official MOTChallenge metrics.
"""
import json
import argparse
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.optimize import linear_sum_assignment
from tracker import Tracker
from motion_tracker import MotionTracker
from kalman_tracker import KalmanTracker


def scenario(seed, frames=100, objects=6, drop=.15, noise=1.5):
    rng=np.random.default_rng(seed)
    origin=rng.uniform(20,250,(objects,2))
    velocity=rng.uniform(-2.5,2.5,(objects,2))
    for t in range(frames):
        observations=[]
        for i in range(objects):
            if rng.random()<drop:
                continue
            x,y=origin[i]+velocity[i]*t+rng.normal(0,noise,2)
            observations.append((i,(x,y,x+18,y+28)))
        if rng.random()<.25:
            x,y=rng.uniform(-50,300,2)
            observations.append((None,(x,y,x+18,y+28)))
        rng.shuffle(observations)
        yield observations


def evaluate(model, observations, gt_total):
    counts=Counter()
    previous={}
    switches=predictions=0
    for frame in observations:
        outputs=model.update([b for _,b in frame])
        if len(outputs)!=len(frame):
            raise AssertionError("Model did not return one prediction per supplied detection")
        predictions+=len(outputs)
        for (true,_),(pred,_) in zip(frame,outputs):
            if true is None:
                continue
            counts[true,pred]+=1
            if true in previous and previous[true]!=pred:
                switches+=1
            previous[true]=pred
    matches=0
    if counts:
        truth=sorted({i for i,_ in counts})
        pred=sorted({j for _,j in counts})
        matrix=np.array([[counts[i,j] for j in pred] for i in truth])
        a,b=linear_sum_assignment(matrix,maximize=True)
        matches=int(matrix[a,b].sum())
    return {"identity_agreement_f1":2*matches/(gt_total+predictions) if gt_total+predictions else 0,
            "identity_switches":switches,"predictions":predictions,"ground_truth_instances":gt_total}


def run():
    output={}
    for name,factory in [("greedy_iou",Tracker),("velocity_assignment",MotionTracker),("kalman_assignment",KalmanTracker)]:
        rows=[evaluate(factory(.2,3),scenario(seed),600) for seed in range(20)]
        output[name]={"mean_identity_agreement_f1":float(np.mean([r["identity_agreement_f1"] for r in rows])),
                      "mean_switches":float(np.mean([r["identity_switches"] for r in rows]))}
    sensitivity={}
    for drop in (0.,.15,.30):
        sensitivity[str(drop)]={}
        for name,factory in [("greedy_iou",Tracker),("velocity_assignment",MotionTracker),("kalman_assignment",KalmanTracker)]:
            rows=[evaluate(factory(.2,3),scenario(seed,drop=drop),600) for seed in range(20,30)]
            values=[r["identity_agreement_f1"] for r in rows]
            sensitivity[str(drop)][name]={"mean":float(np.mean(values)),"std":float(np.std(values,ddof=1))}
    return {"miss_rate_sensitivity":sensitivity,"protocol":"synthetic stress test; 20 fixed seeds, 100 frames, 6 objects, 15% missed observations, noise and false regions; not official IDF1",
            "methods":output}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    r=json.loads(a.report.read_text())
    r["synthetic_stress_test"]=run()
    a.report.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r["synthetic_stress_test"],indent=2))
