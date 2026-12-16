"""Cosine retrieval with exact and approximate FAISS indexes."""
import numpy as np
import faiss

def unit_vectors(values):
    a=np.asarray(values,dtype=np.float32)
    if a.ndim!=2 or not a.shape[0] or not a.shape[1] or not np.isfinite(a).all():
        raise ValueError("Expected finite nonempty vector matrix")
    norm=np.linalg.norm(a,axis=1,keepdims=True)
    if not np.isfinite(norm).all() or np.any(norm<=1e-12):
        raise ValueError("Invalid vector norm")
    return np.ascontiguousarray(a/norm)

class CosineIndex:
    def __init__(self,vectors,approximate=False):
        self.vectors=unit_vectors(vectors)
        n,d=self.vectors.shape
        self.index=faiss.IndexHNSWFlat(d,16,faiss.METRIC_INNER_PRODUCT) if approximate else faiss.IndexFlatIP(d)
        if approximate:
            self.index.hnsw.efConstruction=80
            self.index.hnsw.efSearch=64
        self.index.add(self.vectors)
    def search(self,queries,k=10):
        q=unit_vectors(queries)
        if q.shape[1]!=self.vectors.shape[1] or type(k) is not int or not 1<=k<=len(self.vectors):
            raise ValueError("Invalid query dimension or k")
        scores,ids=self.index.search(q,k)
        if np.any(ids<0) or not np.isfinite(scores).all():
            raise ValueError("Incomplete index result")
        return scores,ids

def overlap_at_k(exact,approx):
    if exact.shape!=approx.shape or exact.ndim!=2 or not exact.size:
        raise ValueError("Incompatible results")
    return float(np.mean([len(set(a)&set(b))/len(a) for a,b in zip(exact,approx)]))

def precision_at_k(ids,labels,query_labels):
    return float((labels[ids]==query_labels[:,None]).mean())
