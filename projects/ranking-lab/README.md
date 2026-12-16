# Recommendation & Ranking Lab

**Personalization · BPR · Matrix factorization · Offline evaluation**

An AI-assisted real-interaction recommendation study with six train-only ranking methods and a practical new-profile CLI and local browser interface.

[Verified interactive release](https://github.com/mehdimt/mehdimt/actions/runs/49796801544) · [Evaluation](../../EVALUATION.md) · [Data sources](../../DATA_SOURCES.md) · [All projects](../../README.md)

## Measured evidence

100,000 MovieLens ratings. Historical official u1 nDCG@10: hybrid **0.4101**, item-CF 0.4085, popularity 0.2606. In the chronological full-catalog split popularity 0.2706 exceeded hybrid 0.2670. Random-split results do not imply temporal or online superiority.

## Architecture and evaluation

Training ratings → six models (popularity, item CF, hybrid, rank-32 SVD, adaptive hybrid, 24-factor BPR) → exclude train-rated items → rank unseen candidates → held-out metrics. Official 80k/20k u1 split, separate global 80% chronological split with tied cutoff timestamps on future side, and train-observed catalog sensitivity. Relevance >= 4; fixed hyperparameters. Metrics include precision, recall, nDCG, MRR, hit rate, coverage, novelty, non-head exposure and genre diversity; cold/sparse/warm segments and paired bootstrap.

## Reproduce from the repository root

Python 3.12; see [shared setup](../../REPRODUCE.md).

```sh
python -m pip install -r requirements-benchmarks.txt
python tools/dataio.py movielens --out data/movielens
python projects/ranking-lab/movielens_benchmark.py data/movielens/ml-100k.zip --out results/ranking.json
python projects/ranking-lab/recommend_movies.py data/movielens/ml-100k.zip --liked 1 50 --exclude 100 --k 5
node --test projects/ranking-lab/ranking.test.mjs
python -m unittest discover -s projects/ranking-lab -v
```

## Try the project

The CLI accepts one-based movie IDs. Empty preferences fall back to popularity. Liked and excluded movies cannot reappear. Real-data acceptance checks uniqueness, ordering, exclusion and repeatability.

## Interactive recommendation demo

Run `python projects/ranking-lab/profile_api.py data/movielens/ml-100k.zip` and open http://127.0.0.1:8002/. Search the local catalog by title, add liked/excluded movies, choose the result count and request recommendations. No preference storage or network data transfer; all catalog metadata is loaded from the locally obtained MovieLens archive. The browser test checks cold-start, personalized results against direct ranking, invalid inputs, and mobile/desktop layout.

## Implementation

| File | Role |
| :--- | :--- |
| [movielens_benchmark.py](movielens_benchmark.py) | Six models and three protocols |
| [bpr.py](bpr.py) | Pairwise factorization |
| [exposure.py](exposure.py) | Novelty and diversity |
| [recommend_movies.py](recommend_movies.py) | New-profile recommendations |
| [profile_api.py](profile_api.py) | Loopback-only recommendation API |
| [profile_ui.html](profile_ui.html) | Interactive catalog and preference editor |
| [ranking.mjs](ranking.mjs) | Original synthetic JavaScript baseline |

## Limitations and attribution

Offline relevance is not user satisfaction, fairness, conversion or production scale. GroupLens [MovieLens 100K](https://grouplens.org/datasets/movielens/100k/) terms apply; no raw ratings or movie metadata are redistributed. [BPR reference](https://arxiv.org/abs/1205.2618). The synthetic JavaScript fixtures remain separate from real-data results.
