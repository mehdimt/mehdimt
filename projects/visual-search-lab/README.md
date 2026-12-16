# Visual Product Search Lab

**Image retrieval · Feature engineering · Python**

A new AI-assisted educational prototype aligned with visual similarity search and intelligent product discovery on [Mehdi's portfolio](https://mehditalebi.com/). It works directly with small RGB pixel arrays rather than preassigned similarity scores.

## Pipeline

RGB image → 2×2 spatial cells → joint RGB histograms → L2 normalization → cosine ranking → deterministic top-k.

![Synthetic visual-search example](example.svg)

The image illustrates the synthetic demonstration: matching red/blue layout ranks above a partial match and a reversed layout. No product photography or private catalog is used.

## Reproduce

```sh
python search.py
python -m unittest -v
```

Python 3.12+, no external dependencies. The example uses generated color swatches. Tests cover ordering, spatial sensitivity, ties, normalization, top-k and invalid inputs.

## Limitations

Color histograms are not semantic image embeddings. Lighting, background, scale and viewpoint can alter rankings; identical colors do not imply identical products. There is no trained model, image-file decoder, external image corpus or vector index. This is a transparent baseline for future comparison with learned embeddings and retrieval evaluation.

## Real-image retrieval benchmark

Compare raw-pixel cosine retrieval with spatial unsigned gradient histograms on real Fashion-MNIST clothing images. Gallery: 1,000 per class from training (10,000). Queries: 100 per class from test (1,000). Fixed seeds 42/43. No query appears by split index in the gallery, no fitting on query labels. Category relevance, not exact SKU matching. Report precision@10, recall@10, hit rate and truncated AP normalized by min(10, number relevant), averaged across queries.

```sh
python -m pip install -r requirements-benchmarks.txt
python tools/dataio.py fashion --out data/fashion
python projects/visual-search-lab/fashion_benchmark.py data/fashion --out results/fashion.json
```

Run from repository root. This is a classical feature baseline; learned embeddings, product identity datasets, FAISS and a user-facing upload interface remain future extensions.

[Data sources and reproducibility](../../DATA_SOURCES.md)

## Extended experiment

The extended benchmark fits a regularized linear class-score embedding on 20,000 training images (2,000 per class), disjoint from the 10,000 gallery images and 1,000 test queries. Fixed alpha=10, seed 44. It uses training category labels and therefore is a supervised category retrieval baseline, not a generic semantic or deep embedding.

See the [Benchmark Observatory](../../dashboard/) for interactive reports.
