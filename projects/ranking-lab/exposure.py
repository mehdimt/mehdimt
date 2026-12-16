"""Train-derived popularity exposure and within-list genre diversity."""
import numpy as np

def list_metrics(ranked,counts,normalized_genres,head):
    ranked=np.asarray(ranked,dtype=int)
    if not len(ranked):
        return np.zeros(3)
    # Laplace smoothing over all items avoids infinite novelty.
    prob=(counts[ranked]+1)/(counts.sum()+len(counts))
    novelty=float(-np.log2(prob).mean())
    tail=float((~head[ranked]).mean())
    if len(ranked)<2:
        diversity=0.
    else:
        z=normalized_genres[ranked]
        i,j=np.triu_indices(len(z),k=1)
        diversity=float(np.clip(1-(z@z.T)[i,j],0,1).mean())
    return np.array([novelty,tail,diversity])

def context(train,genres,items):
    counts=np.bincount([i for _,i,r,_ in train if r>=4],minlength=items)
    observed=np.flatnonzero(counts)
    # Stable top 20% of items with at least one positive rating.
    head=np.zeros(items,dtype=bool)
    ordered=observed[np.argsort(-counts[observed],kind="stable")]
    head[ordered[:int(np.ceil(len(ordered)*.2))]]=True
    g=genres/np.maximum(np.linalg.norm(genres,axis=1,keepdims=True),1e-12)
    return counts,g,head
