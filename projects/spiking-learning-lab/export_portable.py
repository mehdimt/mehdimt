"""Train and export a self-contained offline digit demo; keep test fixtures local."""
import argparse
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import RidgeClassifier
from sklearn.model_selection import train_test_split
from experiment import FeatureMap
ROOT=Path(__file__).parent

def train_bundle():
    data=load_digits()
    x=data.data/16.
    y=data.target
    tr,te=train_test_split(np.arange(len(y)),test_size=.25,stratify=y,random_state=42)
    m=FeatureMap(seed=142)
    train,_=m.spiking(x[tr])
    test,_=m.spiking(x[te])
    clf=RidgeClassifier(alpha=1).fit(train,y[tr])
    model={"format":1,"width":128,"steps":24,"W":m.W.tolist(),"bias":m.bias.tolist(),"E":m.E.tolist(),
           "coef":clf.coef_.tolist(),"intercept":clf.intercept_.tolist(),"classes":clf.classes_.tolist()}
    fixtures=[{"pixels":data.data[idx].tolist(),"digit":int(pred),"scores":score.tolist()}
              for idx,pred,score in zip(te,clf.predict(test),clf.decision_function(test))]
    return model,fixtures

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--fixtures",type=Path,required=True)
    a=p.parse_args()
    model,fixtures=train_bundle()
    html=(ROOT/"portable.html").read_text().replace("/* MODEL_DATA */","const model="+json.dumps(model,allow_nan=False)+";").replace("/* INFERENCE_CODE */",(ROOT/"portable.mjs").read_text().replace("export function ","function "))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(html,encoding="utf-8")
    a.fixtures.write_text(json.dumps({"model":model,"fixtures":fixtures},allow_nan=False),encoding="utf-8")
    print("Exported trained offline model; local parity fixtures:",len(fixtures))
