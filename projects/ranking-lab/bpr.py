"""Seeded pairwise implicit-feedback matrix factorization."""
import numpy as np

def fit_bpr(positive,seen,rank=24,epochs=5,seed=48,lr=.04,reg=.005):
    rng=np.random.default_rng(seed)
    users,items=positive.shape
    P=rng.normal(0,.05,(users,rank)).astype(np.float32)
    Q=rng.normal(0,.05,(items,rank)).astype(np.float32)
    observed=seen.any(axis=0)
    pairs=np.argwhere(positive>0)
    negatives=[np.flatnonzero(~row & observed) for row in seen]
    for _ in range(epochs):
        for u,i in pairs[rng.permutation(len(pairs))]:
            if not len(negatives[u]):
                continue
            j=int(rng.choice(negatives[u]))
            p,q,s=P[u].copy(),Q[i].copy(),Q[j].copy()
            delta=float(p@(q-s))
            g=1/(1+np.exp(np.clip(delta,-30,30)))
            P[u]+=lr*(g*(q-s)-reg*p)
            Q[i]+=lr*(g*p-reg*q)
            Q[j]+=lr*(-g*p-reg*s)
    scores=P@Q.T
    popularity=positive.sum(axis=0)
    scores[positive.sum(axis=1)==0]=popularity/max(float(popularity.max()),1)
    scores[:,~observed]=-1e6
    return scores
