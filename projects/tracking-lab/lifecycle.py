"""Aggregate anonymous track lifetimes; IDs are internal to the experiment."""
from collections import Counter
import statistics

class Lifecycle:
    def __init__(self):
        self.seen={}
        self.last_frame=0
    def update(self,frame,ids):
        ids=list(ids)
        if frame<=self.last_frame or len(ids)!=len(set(ids)):
            raise ValueError("Frames must increase and track IDs be unique per frame")
        self.last_frame=frame
        for tid in ids:
            first,last,count=self.seen.get(tid,(frame,frame,0))
            self.seen[tid]=(first,frame,count+1)
    def summary(self):
        spans=[last-first+1 for first,last,count in self.seen.values()]
        observations=[count for first,last,count in self.seen.values()]
        n=len(spans)
        return {"track_count":n,"median_span_frames":float(statistics.median(spans)) if n else 0.,
                "median_observed_frames":float(statistics.median(observations)) if n else 0.,
                "single_observation_share":sum(x==1 for x in observations)/n if n else 0.,
                "internal_gap_frames":sum(s-o for s,o in zip(spans,observations))}
