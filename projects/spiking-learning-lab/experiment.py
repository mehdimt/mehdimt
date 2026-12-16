"""Reproducible LIF reservoir and broad random-feature learning on handwritten digits."""
import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter
import numpy as np
from sklearn.datasets import load_digits
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.linear_model import RidgeClassifier


class FeatureMap:
    def __init__(self, inputs=64, width=128, seed=51):
        rng=np.random.default_rng(seed)
        self.W=rng.normal(0,1/np.sqrt(inputs),(inputs,width))
        self.bias=rng.uniform(-.5,.5,width)
        self.E=rng.normal(0,1/np.sqrt(width),(width,width))

    def broad(self,x):
        z=np.tanh(x@self.W+self.bias)
        return np.concatenate([x,z,np.tanh(z@self.E)],axis=1)

    def spiking(self,x,steps=24):
        # Constant projected input, leaky integrate-and-fire, soft reset.
        drive=np.maximum(0,x@self.W+self.bias+.3)
        v=np.zeros_like(drive)
        counts=np.zeros_like(drive)
        for _ in range(steps):
            v=.85*v+drive
            spike=v>=1.
            counts+=spike
            v-=spike
        rates=counts/steps
        return np.concatenate([x,rates,np.tanh(rates@self.E)],axis=1),rates


def run():
    data=load_digits()
    x=data.data.astype(np.float64)/16.
    y=data.target
    results=[]
    for seed in [42,43,44,45,46]:
        train,test=train_test_split(np.arange(len(y)),test_size=.25,stratify=y,random_state=seed)
        mapping=FeatureMap(seed=seed+100)
        t=perf_counter()
        train_spikes,rates=mapping.spiking(x[train])
        test_spikes,_=mapping.spiking(x[test])
        methods={}
        for name,a,b in [("linear_ridge",x[train],x[test]),
                         ("broad_random_features",mapping.broad(x[train]),mapping.broad(x[test])),
                         ("lif_only",train_spikes[:,64:192],test_spikes[:,64:192]),
                         ("lif_broad_hybrid",train_spikes,test_spikes)]:
            model=RidgeClassifier(alpha=1.0)
            model.fit(a,y[train])
            pred=model.predict(b)
            methods[name]={"accuracy":float(accuracy_score(y[test],pred)),
                           "macro_f1":float(f1_score(y[test],pred,average="macro")),
                           "confusion_matrix":confusion_matrix(y[test],pred,labels=np.arange(10)).tolist(),
                           "features":a.shape[1]}
        results.append({"seed":seed,"train":len(train),"test":len(test),
                        "train_mean_spike_rate":float(rates.mean()),
                        "elapsed_seconds":perf_counter()-t,"methods":methods})
    # The LIF-only ablation measures whether raw pixels/enhancement nodes contribute.
    summary={}
    for name in results[0]["methods"]:
        summary[name]={metric:{"mean":float(np.mean([r["methods"][name][metric] for r in results])),
                               "std":float(np.std([r["methods"][name][metric] for r in results],ddof=1))}
                       for metric in ["accuracy","macro_f1"]}
    return {"dataset":"scikit-learn load_digits (UCI optical recognition subset)","samples":len(y),
            "dataset_sha256":hashlib.sha256(data.data.astype("<f8").tobytes()+y.astype("<i8").tobytes()).hexdigest(),
            "protocol":"Five fixed stratified 75/25 holdouts; overlapping splits, descriptive mean and SD",
            "parameters":{"width":128,"steps":24,"leak":.85,"ridge_alpha":1.0},
            "methods":summary,"runs":results}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    report=run()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="runs"},indent=2))
