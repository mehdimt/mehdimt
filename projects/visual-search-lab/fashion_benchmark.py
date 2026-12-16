"""Reproducible category retrieval benchmark on Fashion-MNIST."""
import argparse
import gzip
import json
from pathlib import Path
import struct
from time import perf_counter
import numpy as np


def read_idx(path, dimensions):
    with gzip.open(path, "rb") as f:
        magic, = struct.unpack(">I", f.read(4))
        if magic != 0x800 + dimensions:
            raise ValueError("Unexpected IDX header")
        shape = struct.unpack(">" + "I"*dimensions, f.read(4*dimensions))
        if not all(shape) or np.prod(shape, dtype=np.int64) > 60_000_000:
            raise ValueError("Unsupported IDX shape")
        content = f.read(int(np.prod(shape))+1)
    if len(content) != int(np.prod(shape)):
        raise ValueError("Invalid IDX payload size")
    return np.frombuffer(content, dtype=np.uint8).reshape(shape)


def sample(labels, per_class, seed):
    rng = np.random.default_rng(seed)
    return np.concatenate([rng.choice(np.flatnonzero(labels == c), per_class, replace=False)
                           for c in sorted(np.unique(labels))])


def normalize(x):
    norm = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.maximum(norm, 1e-12)


def pixel_features(images):
    return normalize(images.reshape(len(images), -1).astype(np.float32)/255)


def gradient_features(images):
    """4x4 spatial cells, 9 unsigned orientation bins, magnitude-weighted histograms."""
    x = images.astype(np.float32)/255
    gy, gx = np.gradient(x, axis=(1, 2))
    mag = np.hypot(gx, gy)
    bins = np.minimum((np.mod(np.arctan2(gy, gx), np.pi)*9/np.pi).astype(int), 8)
    parts = []
    for y in range(0, 28, 7):
        for z in range(0, 28, 7):
            m, b = mag[:, y:y+7, z:z+7], bins[:, y:y+7, z:z+7]
            cell = np.stack([(m*(b == i)).sum(axis=(1,2)) for i in range(9)], axis=1)
            parts.append(normalize(cell))
    return normalize(np.concatenate(parts, axis=1))


def evaluate(gallery, gallery_y, queries, query_y, k=10):
    if not 0 < k <= len(gallery):
        raise ValueError("Invalid k")
    rows = []
    for start in range(0, len(queries), 64):
        similarity = queries[start:start+64] @ gallery.T
        top = np.argsort(-similarity, axis=1, kind="stable")[:, :k]
        for retrieved, label in zip(top, query_y[start:start+64]):
            hits = gallery_y[retrieved] == label
            relevant = int(np.sum(gallery_y == label))
            precision = float(hits.mean())
            ap = float(np.sum(hits*np.cumsum(hits)/np.arange(1,k+1))/min(k,relevant)) if relevant else 0
            rows.append((precision, float(hits.sum()/relevant) if relevant else 0, ap, float(hits.any())))
    result = np.asarray(rows)
    return dict(zip(["precision_at_k", "recall_at_k", "map_at_k", "hit_rate_at_k"], map(float,result.mean(axis=0))))


def fit_ridge_embedding(images, labels, alpha=10.0):
    """Fit class-score features on a separate training subset, never on queries."""
    x = images.reshape(len(images), -1).astype(np.float64)/255
    mean = x.mean(axis=0)
    x -= mean
    classes = np.unique(labels)
    y = (labels[:,None] == classes[None,:]).astype(np.float64)
    bias = y.mean(axis=0)
    gram = x.T@x + alpha*np.eye(x.shape[1])
    weight = np.linalg.solve(gram,x.T@(y-bias))
    def transform(images):
        a=images.reshape(len(images),-1).astype(np.float64)/255
        return normalize(((a-mean)@weight+bias).astype(np.float32))
    return transform


def run(data):
    train = read_idx(data/"train-images-idx3-ubyte.gz", 3)
    ty = read_idx(data/"train-labels-idx1-ubyte.gz", 1)
    test = read_idx(data/"t10k-images-idx3-ubyte.gz", 3)
    qy = read_idx(data/"t10k-labels-idx1-ubyte.gz", 1)
    if train.shape != (60000,28,28) or test.shape != (10000,28,28) or len(ty)!=len(train) or len(qy)!=len(test):
        raise ValueError("Unexpected Fashion-MNIST split dimensions")
    gi, qi = sample(ty, 1000, 42), sample(qy, 100, 43)
    result = {"dataset": "Fashion-MNIST", "gallery": len(gi), "queries": len(qi), "k": 10,
              "seeds": [42,43], "relevance": "same garment category, not same SKU", "methods": {}}
    # A separate 2,000/class fit subset, excluding gallery indices.
    pool = np.setdiff1d(np.arange(len(train)),gi)
    fi = pool[sample(ty[pool],2000,44)]
    start = perf_counter()
    ridge = fit_ridge_embedding(train[fi],ty[fi])
    result["fit_images"] = len(fi)
    result["ridge_alpha"] = 10.0
    result["ridge_fit_seconds"] = perf_counter()-start
    result["seeds"].append(44)
    for name, features in [("pixels_cosine", pixel_features), ("spatial_gradient_cosine", gradient_features),
                           ("supervised_ridge_scores",ridge)]:
        t = perf_counter()
        metrics = evaluate(features(train[gi]), ty[gi], features(test[qi]), qy[qi])
        metrics["elapsed_seconds"] = perf_counter()-t
        result["methods"][name] = metrics
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    result = run(a.data)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))
