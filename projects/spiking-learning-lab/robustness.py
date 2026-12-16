"""Evaluate fixed models under held-out pixel perturbations, without refitting."""
import argparse
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import RidgeClassifier
from sklearn.metrics import accuracy_score
from experiment import FeatureMap

def perturb(x,kind,seed):
    rng=np.random.default_rng(seed)
    if kind=="clean":
        return x.copy()
    if kind=="gaussian":
        return np.clip(x+rng.normal(0,.15,x.shape),0,1)
    if kind=="pixel_dropout":
        return x*(rng.random(x.shape)>=.20)
    raise ValueError("Unknown perturbation")

def run():
    data=load_digits()
    x=data.data/16.
    y=data.target
    records=[]
    for seed in [42,43,44,45,46]:
        tr,te=train_test_split(np.arange(len(y)),test_size=.25,stratify=y,random_state=seed)
        m=FeatureMap(seed=seed+100)
        maps={"ridge":lambda a:a,"broad":m.broad,"lif":lambda a:m.spiking(a)[1],
              "hybrid":lambda a:m.spiking(a)[0]}
        for name,features in maps.items():
            model=RidgeClassifier(alpha=1).fit(features(x[tr]),y[tr])
            for condition in ["clean","gaussian","pixel_dropout"]:
                altered=perturb(x[te],condition,seed+200)
                accuracy=float(accuracy_score(y[te],model.predict(features(altered))))
                records.append({"seed":seed,"method":name,"condition":condition,"accuracy":accuracy})
    return {"protocol":"Clean training only; fixed held-out noise/dropout, descriptive overlapping splits",
            "conditions":{"gaussian_std":.15,"pixel_dropout_probability":.20},
            "methods":{name:{c+"_accuracy":float(np.mean([r["accuracy"] for r in records if r["method"]==name and r["condition"]==c]))
                       for c in ["clean","gaussian","pixel_dropout"]} for name in maps},"runs":records}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    report=json.loads(a.report.read_text())
    report["robustness"]=run()
    a.report.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(report["robustness"]["methods"],indent=2))
