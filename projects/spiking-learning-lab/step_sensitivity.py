"""Compare fixed LIF simulation budgets; no test-tuned model selection."""
import argparse
import json
from pathlib import Path
from time import perf_counter
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import RidgeClassifier
from sklearn.metrics import accuracy_score
from experiment import FeatureMap

def run():
    data=load_digits()
    x=data.data/16.
    y=data.target
    records=[]
    for seed in [42,43,44,45,46]:
        tr,te=train_test_split(np.arange(len(y)),test_size=.25,stratify=y,random_state=seed)
        m=FeatureMap(seed=seed+100)
        for steps in [4,8,16,24,48]:
            start=perf_counter()
            train,rate=m.spiking(x[tr],steps)
            test,_=m.spiking(x[te],steps)
            elapsed=perf_counter()-start
            model=RidgeClassifier(alpha=1).fit(train,y[tr])
            records.append({"seed":seed,"steps":steps,"accuracy":float(accuracy_score(y[te],model.predict(test))),
                "train_mean_rate":float(rate.mean()),"mean_spikes_per_neuron":float(rate.mean()*steps),
                "feature_seconds":elapsed})
    summary={}
    for steps in [4,8,16,24,48]:
        rows=[r for r in records if r["steps"]==steps]
        summary[str(steps)]={name:float(np.mean([r[name] for r in rows])) for name in
                            ["accuracy","train_mean_rate","mean_spikes_per_neuron","feature_seconds"]}
    return {"protocol":"Five fixed holdouts; separately fit classifier at each simulation budget. Descriptive, not tuning; CPU time and spike count are not hardware energy.",
            "methods":summary,"runs":records}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    result=run()
    report=json.loads(a.report.read_text())
    report["step_sensitivity"]=result
    a.report.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result["methods"],indent=2))
