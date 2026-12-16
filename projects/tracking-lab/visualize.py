"""Render local anonymous moving-region overlays; never upload the source video."""
import argparse
import json
import math
from pathlib import Path
import cv2
from tracker import Tracker
from motion_tracker import MotionTracker
from kalman_tracker import KalmanTracker

MODELS={"greedy":Tracker,"velocity":MotionTracker,"kalman":KalmanTracker}

def color(tid):
    return tuple(int(80+(tid*n)%176) for n in (53,97,131))

def render(source,target,method="kalman",limit=250):
    if source.resolve()==target.resolve() or not 21<=limit<=3000 or target.suffix.lower()!=".avi":
        raise ValueError("Use a separate AVI output and 21–3000 frames")
    if target.exists():
        raise FileExistsError("Output already exists")
    model=MODELS[method](.2,3)
    cap=cv2.VideoCapture(str(source))
    writer=None
    frames=regions=0
    subtract=cv2.createBackgroundSubtractorMOG2(history=200,varThreshold=24,detectShadows=False)
    try:
        if not cap.isOpened():
            raise ValueError("Cannot decode input video")
        fps=cap.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or fps<=0:
            fps=25.
        while frames<limit:
            ok,frame=cap.read()
            if not ok:
                break
            frames+=1
            if writer is None:
                height,width=frame.shape[:2]
                if not 0<height<=2160 or not 0<width<=3840:
                    raise ValueError("Unsupported frame size")
                target.parent.mkdir(parents=True,exist_ok=True)
                writer=cv2.VideoWriter(str(target),cv2.VideoWriter_fourcc(*"MJPG"),fps,(width,height))
                if not writer.isOpened():
                    raise ValueError("Cannot encode MJPEG AVI")
            mask=subtract.apply(frame)
            if frames>20:
                mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
                mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(7,7)))
                n,_,stats,_=cv2.connectedComponentsWithStats(mask,connectivity=8)
                boxes=sorted((float(x),float(y),float(x+w),float(y+h)) for x,y,w,h,area in stats[1:n]
                             if area>=120 and w>=6 and h>=10)
                regions+=len(boxes)
                for tid,box in model.update(boxes):
                    x,y,x2,y2=map(int,box)
                    cv2.rectangle(frame,(x,y),(x2,y2),color(tid),2)
                    cv2.putText(frame,f"Region {tid}",(x,max(12,y-4)),cv2.FONT_HERSHEY_SIMPLEX,.45,color(tid),1)
            cv2.putText(frame,f"{method} | frame {frames} | motion regions", (8,18),
                        cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1)
            writer.write(frame)
        if frames<=20 or regions==0:
            raise ValueError("Insufficient frames or moving regions")
    finally:
        cap.release()
        if writer is not None:
            writer.release()
    # Read the encoded output back to verify frame count, not just file existence.
    check=cv2.VideoCapture(str(target))
    decoded=0
    try:
        while True:
            ok,_=check.read()
            if not ok:
                break
            decoded+=1
    finally:
        check.release()
    if decoded!=frames:
        raise ValueError("Rendered frame count mismatch")
    return {"method":method,"source_frames":frames,"rendered_frames":decoded,"motion_regions":regions,
            "protocol":"local visualization, not annotated MOT accuracy"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--method",choices=MODELS,default="kalman")
    p.add_argument("--frames",type=int,default=250)
    a=p.parse_args()
    print(json.dumps(render(a.source,a.out,a.method,a.frames),indent=2))
