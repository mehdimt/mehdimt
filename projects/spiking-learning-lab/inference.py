"""Reusable digit classifier with fixed random-feature and spike-rate maps."""
import argparse
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import RidgeClassifier
from sklearn.model_selection import train_test_split
from experiment import FeatureMap

def train(seed=42,method="hybrid"):
    data=load_digits()
    x=data.data/16.
    y=data.target
    tr,te=train_test_split(np.arange(len(y)),test_size=.25,stratify=y,random_state=seed)
    mapping=FeatureMap(seed=seed+100)
    transforms={"ridge":lambda a:a,"broad":mapping.broad,"lif":lambda a:mapping.spiking(a)[1],
                "hybrid":lambda a:mapping.spiking(a)[0]}
    transform=transforms[method]
    model=RidgeClassifier(alpha=1).fit(transform(x[tr]),y[tr])
    def predict(pixels):
        a=np.asarray(pixels)
        if a.shape!=(8,8) or not np.issubdtype(a.dtype,np.number) or not np.isfinite(a).all() or np.any((a<0)|(a>16)):
            raise ValueError("Expected finite 8x8 digit pixels in [0,16]")
        scores=model.decision_function(transform(a.reshape(1,64)/16.))[0]
        order=np.argsort(-scores,kind="stable")
        return {"predicted_digit":int(model.classes_[order[0]]),
                "top_three":[{"digit":int(model.classes_[i]),"decision_score":float(scores[i])} for i in order[:3]]}
    return predict,x[te].reshape(-1,8,8)*16,y[te]

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--method",choices=["ridge","broad","lif","hybrid"],default="hybrid")
    p.add_argument("--image",type=Path,help="JSON 8x8 array with pixel values 0–16")
    a=p.parse_args()
    predict,heldout,labels=train(method=a.method)
    result=predict(json.loads(a.image.read_text()) if a.image else heldout[0])
    if a.image is None:
        result["held_out_true_digit"]=int(labels[0])
    print(json.dumps(result,indent=2,allow_nan=False))
