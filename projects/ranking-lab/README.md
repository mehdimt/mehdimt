# Ranking & Retrieval Lab

A small, reproducible **AI-assisted portfolio example** of content-based recommendation and offline ranking evaluation. This is a new educational demonstration, not a production recommender or a claim of prior research results.

## Run

Requires Node.js 20+; no packages, external datasets, secrets or network calls.

```sh
node demo.mjs
node --test ranking.test.mjs
```

## Design

```mermaid
flowchart LR
  A[Synthetic item vectors] --> C[Cosine scoring]
  B[Query vector] --> C
  C --> D[Exclude seen items]
  D --> E[Stable top-k ranking]
  E --> F[Offline evaluation]
  G[Held-out relevance labels] --> F
```

- Normalized cosine similarity, with zero vectors assigned zero score.
- Deterministic tie-breaking by item ID; duplicate identifiers and invalid dimensions are rejected.
- Precision@k, recall@k and binary nDCG@k. Precision uses the requested k as its denominator even when fewer results are returned.
- Empty relevance sets return zero for recall and nDCG.

## Example

The synthetic query excludes item A; the top two results are B and D. The illustrative held-out relevant set is B and C, so precision@2 and recall@2 are both 0.5. This deliberately imperfect example demonstrates evaluation, not performance on real data.

## Limitations

The item vectors and relevance labels are hand-authored synthetic fixtures. There is no trained model, live personalization, production traffic, or external dataset evaluation. The implementation scores all items in memory; approximate nearest-neighbor indexing and larger-scale evaluation are possible extensions.

## Files

- `ranking.mjs`: retrieval and metric functions.
- `demo.mjs`: reproducible example.
- `ranking.test.mjs`: nine tests for ranking, metrics and edge cases.


## Real-interaction recommendation benchmark

The additional Python benchmark uses the official MovieLens 100K u1 split (80,000 training and 20,000 test ratings), not synthetic ratings. Compare train-only popularity, item-item cosine collaborative filtering and a fixed hybrid of CF, genre similarity and popularity. Positive feedback/relevance means rating >= 4. Exclude every train-rated item from candidate ranking, including low ratings. Evaluate users with at least one held-out positive rating, full item catalog, macro precision/recall/nDCG@10 and catalog coverage. Hybrid weights are fixed, not tuned on test. This split is random, not chronological; no online conversion claims.

```sh
python -m pip install -r requirements-benchmarks.txt
python tools/dataio.py movielens --out data/movielens
python projects/ranking-lab/movielens_benchmark.py data/movielens/ml-100k.zip --out results/ranking.json
```

Run from repository root. See [data terms](../../DATA_SOURCES.md); raw ratings are not committed.

[Data sources and reproducibility](../../DATA_SOURCES.md)

## Extended experiment

The extended benchmark adds fixed-rank (32) truncated SVD over training positives and a separate global chronological 80% timestamp holdout. Equal cutoff timestamps are assigned to the future split. All methods are evaluated on each protocol with train-rated items excluded. The random split and temporal split are reported separately; no test-driven tuning.

See the [Benchmark Observatory](../../dashboard/) for interactive reports.

## Cold-start and robustness evaluation

A fifth model, adaptive hybrid, shrinks the personalized score toward popularity using training-positive support n/(n+10). No test-driven fitting or weight tuning. Each split now reports cold users (no positive train ratings), sparse (1–9 positives), warm (10+), and a paired 1,000-replicate user bootstrap interval for adaptive-hybrid minus popularity nDCG. This is a descriptive interval conditional on the dataset/protocol, not a significance claim across deployments. A separate chronological sensitivity analysis limits the candidate catalog to items observed in training, reports excluded relevant interactions, and redefines relevance within that catalog. Compare methods within the same protocol; results across different candidate policies are not directly interchangeable.

## Additional evaluation

All ranking protocols additionally report Hit Rate@K and Mean Reciprocal Rank@K; relevant ratings and candidate exclusions remain unchanged.

## Reusable engineering and evaluation

The sixth model is a seeded BPR factorization (24 latent factors, 5 epochs, regularized pairwise SGD). Negative examples come only from unrated train-observed items. Cold users fall back to popularity. The same split and candidate protocols evaluate it; no claimed improvement before CI. Reference: [Rendle et al., BPR](https://arxiv.org/abs/1205.2618).

## Practical workflow

Run `python projects/ranking-lab/recommend_movies.py data/movielens/ml-100k.zip --liked 1 50 --exclude 100 --k 5` for recommendations for a newly specified profile using one-based MovieLens IDs. Train-only co-occurrence, genres and popularity; excluded and liked items cannot reappear. The CI checks actual MovieLens recommendations without publishing individual ratings or movie metadata artifacts.

## Release acceptance extensions

The real-data profile acceptance check exercises cold and liked/excluded profiles, verifies unique recommendations, stable ordering, and repeatability; the report contains only acceptance metadata, not ratings.

## Deeper evaluation

Each protocol additionally reports train-derived novelty in bits (Laplace-smoothed positive counts), exposure outside the top 20% of positive-observed items, and within-list cosine genre diversity. These are descriptive beyond-accuracy metrics, not fairness or user satisfaction guarantees.
