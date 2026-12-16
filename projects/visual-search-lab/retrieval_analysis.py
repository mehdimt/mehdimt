"""Category-level error analysis and paired query bootstrap on fixed test data."""
import argparse
import json
from pathlib import Path
import numpy as np
from fashion_benchmark import read_idx, sample, pixel_features
from model_bundle import SearchEngine
from deep_retrieval import embed, CLASSES

def precision_rows(gallery, labels, queries, query_labels,k=10):
    if not 0<k<=len(gallery) or not len(queries) or len(queries)!=len(query_labels) or len(gallery)!=len(labels):
        raise ValueError("Invalid retrieval data")
    values=[]
    for start in range(0,len(queries),64):
        top=np.argsort(-(queries[start:start+64]@gallery.T),axis=1,kind="stable")[:,:k]
        values.extend((labels[top]==query_labels[start:start+64,None]).mean(axis=1))
    return np.asarray(values)

def paired_summary(baseline,model,labels,replicates=1000,seed=57):
    if not len(labels) or not (len(baseline)==len(model)==len(labels)) or replicates<2:
        raise ValueError("Invalid paired queries")
    baseline,model,labels=map(np.asarray,(baseline,model,labels))
    delta=model-baseline
    rng=np.random.default_rng(seed)
    strata=[np.flatnonzero(labels==c) for c in np.unique(labels)]
    sums=np.zeros(replicates)
    classes={}
    for idx in strata:
        c=int(labels[idx[0]])
        classes[CLASSES[c]]={"queries":len(idx),"pixel_precision":float(baseline[idx].mean()),
                             "cnn_precision":float(model[idx].mean()),"difference":float(delta[idx].mean())}
        sums+=delta[idx[rng.integers(0,len(idx),size=(replicates,len(idx)))]].sum(axis=1)
    return {"protocol":"Paired query bootstrap stratified by category; fixed gallery and trained model",
            "per_class":classes,"mean_difference":float(delta.mean()),
            "bootstrap_95_percentile":(np.quantile(sums/len(labels),[.025,.975])).tolist(),
            "replicates":replicates,"seed":seed}

def run(data,bundle):
    engine=SearchEngine(bundle)
    train=read_idx(data/"train-images-idx3-ubyte.gz",3)
    ty=read_idx(data/"train-labels-idx1-ubyte.gz",1)
    test=read_idx(data/"t10k-images-idx3-ubyte.gz",3)
    qy=read_idx(data/"t10k-labels-idx1-ubyte.gz",1)
    gi=sample(ty,1000,42)
    qi=sample(qy,100,43)
    if not np.array_equal(engine.images,train[gi]) or not np.array_equal(engine.labels,ty[gi]):
        raise ValueError("Bundle gallery does not match fixed split")
    baseline=precision_rows(pixel_features(train[gi]),ty[gi],pixel_features(test[qi]),qy[qi])
    vectors,_=embed(engine.model,test[qi],qy[qi])
    model=precision_rows(engine.vectors,ty[gi],vectors,qy[qi])
    return paired_summary(baseline,model,qy[qi])

if __name__=="__main__":
    import torch
    torch.set_num_threads(2)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("bundle",type=Path)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    result=run(a.data,a.bundle)
    report=json.loads(a.report.read_text())
    report["retrieval_analysis"]=result
    a.report.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,indent=2))
