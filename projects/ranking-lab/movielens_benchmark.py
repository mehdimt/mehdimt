"""MovieLens 100K official u1 split: popularity, item CF and genre hybrid."""
import argparse
import json
from pathlib import Path
from time import perf_counter
import zipfile
import numpy as np
from bpr import fit_bpr
from exposure import context,list_metrics


def read_ratings(archive, member):
    rows = []
    for line in archive.read("ml-100k/"+member).decode("ascii").splitlines():
        user, item, rating, timestamp = map(int,line.split())
        if not 1<=user<=943 or not 1<=item<=1682 or not 1<=rating<=5:
            raise ValueError("Invalid MovieLens rating")
        rows.append((user-1,item-1,rating,timestamp))
    return rows


def metrics(ranked, relevant, k):
    hits = np.isin(ranked[:k], list(relevant))
    discounts = 1/np.log2(np.arange(2,k+2))
    return np.array([hits.sum()/k, hits.sum()/len(relevant),
                     (hits*discounts[:len(hits)]).sum()/discounts[:min(k,len(relevant))].sum()])


def fit(train, genres, users=943, items=1682):
    seen = np.zeros((users,items), dtype=bool)
    positive = np.zeros((users,items), dtype=np.float32)
    for u,i,r,_ in train:
        seen[u,i] = True
        positive[u,i] = r>=4
    pop = positive.sum(axis=0)
    pop = pop/max(float(pop.max()),1)
    denom = np.maximum(np.sqrt(positive.sum(axis=0)),1)
    similarity = (positive.T @ positive) / denom[:,None] / denom[None,:]
    np.fill_diagonal(similarity,0)
    # Normalize rows of the user/item-score matrix so hybrid weights have comparable scales.
    cf = positive @ similarity
    cf /= np.maximum(cf.max(axis=1,keepdims=True),1e-12)
    normalized_genres = genres/np.maximum(np.linalg.norm(genres,axis=1,keepdims=True),1e-12)
    profiles = positive @ normalized_genres
    profiles /= np.maximum(np.linalg.norm(profiles,axis=1,keepdims=True),1e-12)
    content = profiles @ normalized_genres.T
    # Fixed rank; no test-set hyperparameter selection.
    u,s,vt=np.linalg.svd(positive,full_matrices=False)
    rank=min(32,len(s))
    latent=(u[:,:rank]*s[:rank])@vt[:rank]
    # Shrink personalized scores toward popularity for sparse histories.
    support=positive.sum(axis=1,keepdims=True)
    weight=support/(support+10.0)
    adaptive=weight*(.7*cf+.3*content)+(1-weight)*pop
    return seen, {"bpr_factorization":fit_bpr(positive,seen), "adaptive_hybrid": adaptive, "truncated_svd": latent, "popularity": np.broadcast_to(pop, cf.shape), "item_cosine_cf": cf,
                  "hybrid": .7*cf + .2*content + .1*pop}


def evaluate(train, test, genres, k=10, users=943, items=1682, known_catalog_only=False):
    if not 0<k<=items:
        raise ValueError("Invalid k")
    seen,scores = fit(train,genres,users,items)
    available=seen.any(axis=0) if known_catalog_only else np.ones(items,dtype=bool)
    truth = [set() for _ in range(users)]
    excluded_relevant=0
    for u,i,r,_ in test:
        if seen[u,i]:
            raise ValueError("Train/test interaction overlap")
        if r>=4:
            if available[i]:
                truth[u].add(i)
            else:
                excluded_relevant+=1
    active = [u for u in range(users) if truth[u]]
    if not active:
        raise ValueError("No relevant test ratings")
    output = {}
    per_user={}
    exposure_context=context(train,genres,items)
    support=np.zeros(users,dtype=int)
    for u,i,r,_ in train:
        support[u]+=int(r>=4)
    for name, matrix in scores.items():
        rows=[]
        coverage=set()
        hit_users=0
        reciprocal=[]
        exposures=[]
        for u in active:
            order=np.argsort(-matrix[u],kind="stable")
            ranked=order[(~seen[u,order]) & available[order]][:k]
            rows.append(metrics(ranked,truth[u],k))
            coverage.update(map(int,ranked))
            exposures.append(list_metrics(ranked,*exposure_context))
            hits=np.flatnonzero(np.isin(ranked,list(truth[u])))
            hit_users+=int(len(hits)>0)
            reciprocal.append(1/float(hits[0]+1) if len(hits) else 0.)
        output[name] = dict(zip(["precision_at_k","recall_at_k","ndcg_at_k"], map(float,np.mean(rows,axis=0))))
        output[name]["catalog_coverage"] = len(coverage)/int(available.sum())
        output[name]["hit_rate_at_k"]=hit_users/len(active)
        output[name]["mrr_at_k"]=float(np.mean(reciprocal))
        output[name].update(dict(zip(["novelty_bits_at_k","non_head_share_at_k","genre_diversity_at_k"],map(float,np.mean(exposures,axis=0)))))
        per_user[name]=np.asarray(rows)
    segments={}
    for label,mask in [("cold_no_positive",support[active]==0),("sparse_1_to_9", (support[active]>0)&(support[active]<10)),
                       ("warm_10_plus",support[active]>=10)]:
        if mask.any():
            segments[label]={"users":int(mask.sum()),"ndcg_at_k":{name:float(rows[mask,2].mean()) for name,rows in per_user.items()}}
    # Paired user bootstrap, fixed seed, descriptive percentile interval.
    difference=per_user["adaptive_hybrid"][:,2]-per_user["popularity"][:,2]
    rng=np.random.default_rng(47)
    draws=difference[rng.integers(0,len(difference),size=(1000,len(difference)))].mean(axis=1)
    return {"evaluated_users":len(active),"k":k,"methods":output,"segments":segments,
            "candidate_catalog":"train-observed items" if known_catalog_only else "full metadata catalog",
            "candidate_items":int(available.sum()),"excluded_relevant_interactions":excluded_relevant,
            "adaptive_minus_popularity_ndcg":{"mean":float(difference.mean()),
              "bootstrap_95_percentile":[float(x) for x in np.quantile(draws,[.025,.975])],"replicates":1000,"seed":47}}


def run(path):
    t=perf_counter()
    with zipfile.ZipFile(path) as z:
        train,test=read_ratings(z,"u1.base"),read_ratings(z,"u1.test")
        if len(train)!=80000 or len(test)!=20000:
            raise ValueError("Unexpected official split size")
        genres=np.zeros((1682,19),dtype=np.float32)
        ids=set()
        for line in z.read("ml-100k/u.item").decode("latin-1").splitlines():
            p=line.split("|")
            i=int(p[0])-1
            if not 0<=i<1682 or i in ids or len(p)!=24:
                raise ValueError("Invalid movie metadata")
            ids.add(i)
            genres[i]=list(map(int,p[5:]))
        if len(ids)!=1682:
            raise ValueError("Incomplete movie metadata")
    result=evaluate(train,test,genres)
    all_rows=sorted(train+test,key=lambda row:row[3])
    cutoff=all_rows[int(.8*len(all_rows))][3]
    past=[r for r in all_rows if r[3]<cutoff]
    future=[r for r in all_rows if r[3]>=cutoff]
    # Global cutoff, equal timestamps entirely on the future side.
    temporal=evaluate(past,future,genres)
    temporal.update(train_ratings=len(past),test_ratings=len(future),cutoff_unix=cutoff)
    result["temporal_protocol"]=temporal
    known=evaluate(past,future,genres,known_catalog_only=True)
    known.update(train_ratings=len(past),test_ratings=len(future),cutoff_unix=cutoff)
    result["temporal_known_catalog"]=known
    result["svd_rank"]=32
    result.update(dataset="MovieLens 100K",split="official u1.base/u1.test (random, not temporal)",
                  train_ratings=len(train),test_ratings=len(test),relevance="rating >= 4",elapsed_seconds=perf_counter()-t)
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    result=run(a.dataset)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
