"""Interactive-profile movie recommendation from public MovieLens training data."""
import argparse
import json
from pathlib import Path
import zipfile
import numpy as np
from movielens_benchmark import read_ratings

def recommend(positive,genres,liked,excluded,k=10):
    items=positive.shape[1]
    if genres.shape[0]!=items or not 1<=k<=20:
        raise ValueError("Invalid catalog or k")
    liked=sorted(set(liked))
    excluded=set(excluded)|set(liked)
    if any(type(i) is not int or not 0<=i<items for i in excluded):
        raise ValueError("Movie ID outside catalog")
    pop=positive.sum(axis=0).astype(float)
    available=pop>0
    pop/=max(float(pop.max()),1)
    score=pop.copy()
    if liked:
        norm=np.maximum(np.sqrt(positive.sum(axis=0)),1)
        cf=(positive[:,liked].T@positive)/norm[liked,None]/norm[None,:]
        cf=cf.mean(axis=0)
        g=genres/np.maximum(np.linalg.norm(genres,axis=1,keepdims=True),1e-12)
        content=(g[liked]@g.T).mean(axis=0)
        score=.6*cf+.3*content+.1*pop
    order=np.argsort(-score,kind="stable")
    return [(int(i),float(score[i])) for i in order if available[i] and i not in excluded][:k]

def load_catalog(path):
    with zipfile.ZipFile(path) as z:
        ratings=read_ratings(z,"u1.base")
        titles={}
        genres=np.zeros((1682,19),dtype=np.float32)
        for line in z.read("ml-100k/u.item").decode("latin-1").splitlines():
            p=line.split("|")
            i=int(p[0])-1
            if not 0<=i<1682 or i in titles or len(p)!=24:
                raise ValueError("Invalid movie metadata")
            titles[i]=p[1]
            genres[i]=list(map(int,p[5:]))
    if len(titles)!=1682 or len(ratings)!=80000:
        raise ValueError("Unexpected MovieLens data")
    positive=np.zeros((943,1682),dtype=np.float32)
    for u,i,r,_ in ratings:
        positive[u,i]=r>=4
    return positive,genres,titles

def run(path,liked,excluded,k):
    positive,genres,titles=load_catalog(path)
    rows=recommend(positive,genres,liked,excluded,k)
    return {"protocol":"new profile, train-only hybrid; popularity without preferences",
            "recommendations":[{"movie_id":i+1,"title":titles[i],"score":v} for i,v in rows]}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset",type=Path)
    p.add_argument("--liked",type=int,nargs="*",default=[],help="One-based movie IDs")
    p.add_argument("--exclude",type=int,nargs="*",default=[])
    p.add_argument("--k",type=int,default=10)
    a=p.parse_args()
    print(json.dumps(run(a.dataset,[i-1 for i in a.liked],[i-1 for i in a.exclude],a.k),indent=2))
