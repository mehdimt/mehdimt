"""Center/velocity Kalman filter with IoU-gated global data association."""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import linear_sum_assignment
from tracker import iou, validate_box

F = np.array([[1.,0,1,0],[0,1,0,1],[0,0,1,0],[0,0,0,1]])
H = np.array([[1.,0,0,0],[0,1,0,0]])
Q = np.array([[.25,0,.5,0],[0,.25,0,.5],[.5,0,1,0],[0,.5,0,1]]) * 4
R = np.eye(2)*4
I = np.eye(4)


def observation(box):
    a,b,c,d=box
    return np.array([(a+c)/2,(b+d)/2]), np.array([c-a,d-b])


@dataclass
class State:
    x: np.ndarray
    P: np.ndarray
    size: np.ndarray
    missed: int=0

    def predict(self):
        self.x=F@self.x
        self.P=F@self.P@F.T+Q

    def box(self):
        cx,cy=self.x[:2]
        w,h=self.size
        return (cx-w/2,cy-h/2,cx+w/2,cy+h/2)

    def update(self, box):
        z,self.size=observation(box)
        S=H@self.P@H.T+R
        K=np.linalg.solve(S,H@self.P).T
        self.x=self.x+K@(z-H@self.x)
        A=I-K@H
        self.P=A@self.P@A.T+K@R@K.T
        self.missed=0


class KalmanTracker:
    def __init__(self, threshold=.2, max_missed=3):
        if not 0<threshold<=1 or type(max_missed) is not int or max_missed<0:
            raise ValueError("Invalid tracking parameters")
        self.threshold,self.max_missed=threshold,max_missed
        self.tracks={}
        self.next_id=1

    def update(self,detections):
        boxes=[tuple(b) for b in detections]
        for b in boxes:
            validate_box(b)
        ids=sorted(self.tracks)
        for tid in ids:
            self.tracks[tid].predict()
        matched={}
        used=set()
        if ids and boxes:
            scores=np.array([[iou(self.tracks[tid].box(),b) for b in boxes] for tid in ids])
            reward=np.where(scores>=self.threshold,len(ids)+len(boxes)+scores,0)
            rows,cols=linear_sum_assignment(reward,maximize=True)
            for i,j in zip(rows,cols):
                if scores[i,j]<self.threshold:
                    continue
                tid=ids[i]
                self.tracks[tid].update(boxes[j])
                matched[j]=tid
                used.add(tid)
        for tid in ids:
            if tid not in used:
                self.tracks[tid].missed+=1
                if self.tracks[tid].missed>self.max_missed:
                    del self.tracks[tid]
        for j,b in enumerate(boxes):
            if j not in matched:
                z,size=observation(b)
                tid=self.next_id
                self.next_id+=1
                self.tracks[tid]=State(np.r_[z,0.,0.],np.diag([10.,10.,100.,100.]),size)
                matched[j]=tid
        return [(matched[j],b) for j,b in enumerate(boxes)]
